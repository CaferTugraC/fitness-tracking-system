<#
.SYNOPSIS
    Builds, seeds, applies validation rules, or registers saved MS Access QueryDefs
    from sql/ scripts as the single source of truth.

.DESCRIPTION
    Uses the native Microsoft Access DAO engine (DAO.DBEngine.120) so no external
    ODBC drivers or Python packages are required. Close MS Access before running.

.PARAMETER Mode
    SeedOnly    - Keeps existing tables/data, skips already-inserted rows (duplicate PK),
                  and inserts only missing rows from sql/02_seed_data.sql.
    Rebuild     - Drops existing project tables (00_drop_tables.sql), creates tables
                  (01_create_tables.sql), applies MS Access Validation Rules, and runs
                  02_seed_data.sql.
    ApplyRules  - Applies only the MS Access field/table Validation Rules to existing tables.
    SaveQueries - Registers all "-- @query: <name>" statements from sql/ files as native
                  MS Access Saved Queries (QueryDefs) in execution order.

.PARAMETER CleanQueries
    When used with -Mode SaveQueries (or -Mode Rebuild), removes all existing non-system
    saved queries before registering the ordered queries from sql/.

.PARAMETER DbPath
    Path to the target .accdb file. Defaults to database/fitness-tracking-system.accdb.

.EXAMPLE
    .\scripts\build_db.ps1 -Mode SeedOnly
    .\scripts\build_db.ps1 -Mode SaveQueries -CleanQueries
    .\scripts\build_db.ps1 -Mode Rebuild -CleanQueries
#>
param(
    [ValidateSet("SeedOnly", "Rebuild", "ApplyRules", "SaveQueries")]
    [string]$Mode = "SeedOnly",

    [switch]$CleanQueries,

    [string]$DbPath = (Join-Path $PSScriptRoot "..\database\fitness-tracking-system.accdb")
)

$ErrorActionPreference = "Stop"

$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$SqlDir   = Join-Path $RepoRoot "sql"
$ResolvedDbPath = [System.IO.Path]::GetFullPath($DbPath)

$CreateNewDb = $false
if (-not (Test-Path $ResolvedDbPath)) {
    if ($Mode -ne "Rebuild") {
        throw "Database file not found: $ResolvedDbPath (run with -Mode Rebuild to create it)"
    }
    $CreateNewDb = $true
}

function Get-NamedSqlStatements {
    param([string]$FilePath)
    $lines = Get-Content -Path $FilePath -Encoding UTF8
    $items = @()
    $currentName = $null
    $buffer = New-Object System.Collections.Generic.List[string]

    foreach ($line in $lines) {
        if ($line -match '^\s*--\s*@query:\s*(.+?)\s*$') {
            $currentName = $Matches[1].Trim()
            continue
        }
        if ($line -match '^\s*--') {
            continue
        }
        if ($line.Trim().Length -eq 0 -and $buffer.Count -eq 0) {
            continue
        }
        $buffer.Add($line)
        if ($line.TrimEnd().EndsWith(';')) {
            $sqlText = (($buffer -join "`n").Trim()).TrimEnd(';').Trim()
            if ($sqlText.Length -gt 0) {
                $items += [PSCustomObject]@{
                    Name = $currentName
                    Sql  = $sqlText
                }
            }
            $buffer.Clear()
            $currentName = $null
        }
    }
    return $items
}

function Test-TableExists {
    param($Db, [string]$TableName)
    foreach ($t in $Db.TableDefs) {
        if ($t.Name -ieq $TableName) { return $true }
    }
    return $false
}

function Test-QueryExists {
    param($Db, [string]$QueryName)
    foreach ($q in $Db.QueryDefs) {
        if ($q.Name -ieq $QueryName) { return $true }
    }
    return $false
}

function Apply-ValidationRules {
    param($Db)

    # Tables created via DDL in this session are not visible until the collection is refreshed.
    $Db.TableDefs.Refresh()

    $fieldRules = @(
        @{ Table = "users";              Field = "user_id";          Rule = 'Like "###########"';                                Text = "User ID must be exactly 11 digits." },
        @{ Table = "users";              Field = "age";              Rule = "> 0 And <= 120";                                    Text = "Age must be between 1 and 120." },
        @{ Table = "users";              Field = "gender";           Rule = 'In ("Male","Female","Other")';                      Text = "Gender must be Male, Female, or Other." },
        @{ Table = "program_activities"; Field = "order_no";         Rule = ">= 1";                                              Text = "Order number must be at least 1." },
        @{ Table = "activity_details";   Field = "duration_minutes"; Rule = "> 0";                                               Text = "Duration must be greater than 0 minutes." },
        @{ Table = "activity_details";   Field = "intensity_rpe";    Rule = "Between 1 And 10";                                  Text = "Intensity (RPE) must be between 1 and 10." },
        @{ Table = "activity_details";   Field = "heart_rate";       Rule = "> 0 And <= 250";                                    Text = "Heart rate must be between 1 and 250 bpm." },
        @{ Table = "meals";              Field = "meal_type";        Rule = 'In ("Breakfast","Lunch","Dinner","Snack","Other")'; Text = "Meal type must be Breakfast, Lunch, Dinner, Snack, or Other." },
        @{ Table = "meals";              Field = "calories";         Rule = "> 0";                                               Text = "Calories must be greater than 0." }
    )

    foreach ($r in $fieldRules) {
        $td = $Db.TableDefs.Item($r.Table)
        $fld = $td.Fields.Item($r.Field)
        $fld.ValidationRule = $r.Rule
        $fld.ValidationText = $r.Text
    }

    $wp = $Db.TableDefs.Item("workout_programs")
    $wp.ValidationRule = "[end_date] >= [start_date]"
    $wp.ValidationText = "End date must be on or after start date."

    Write-Host "Applied 10 MS Access Validation Rules." -ForegroundColor Green
}

function Sync-SavedQueries {
    param($Db, [switch]$Clean)

    if ($Clean) {
        $existing = @()
        foreach ($q in $Db.QueryDefs) {
            if (-not $q.Name.StartsWith("~")) {
                $existing += $q.Name
            }
        }
        foreach ($qName in $existing) {
            $Db.QueryDefs.Delete($qName)
        }
        Write-Host "Removed $($existing.Count) existing saved queries." -ForegroundColor Yellow
    }

    $sqlFiles = @()
    foreach ($name in @("00_drop_tables.sql", "01_create_tables.sql", "02_seed_data.sql", "03_views.sql")) {
        $p = Join-Path $SqlDir $name
        if (Test-Path $p) { $sqlFiles += $p }
    }
    $queriesSubDir = Join-Path $SqlDir "queries"
    if (Test-Path $queriesSubDir) {
        Get-ChildItem -Path $queriesSubDir -Filter "*.sql" | Sort-Object Name | ForEach-Object {
            $sqlFiles += $_.FullName
        }
    }

    $created = 0
    $updated = 0

    foreach ($file in $sqlFiles) {
        $stmts = Get-NamedSqlStatements -FilePath $file
        foreach ($item in $stmts) {
            if (-not $item.Name) { continue }
            if (Test-QueryExists -Db $Db -QueryName $item.Name) {
                $qdf = $Db.QueryDefs.Item($item.Name)
                $qdf.SQL = $item.Sql
                $updated++
            } else {
                [void]$Db.CreateQueryDef($item.Name, $item.Sql)
                $created++
            }
        }
    }

    Write-Host "Saved queries synced: $created created, $updated updated." -ForegroundColor Green
}

$dbFailOnError = 128
$dao = $null
$db  = $null

try {
    $dao = New-Object -ComObject "DAO.DBEngine.120"
    if ($CreateNewDb) {
        $dbDir = Split-Path -Parent $ResolvedDbPath
        if (-not (Test-Path $dbDir)) { New-Item -ItemType Directory -Path $dbDir | Out-Null }
        # dbLangGeneral locale; DAO.DBEngine.120 creates the .accdb (ACE) format by default.
        $db = $dao.CreateDatabase($ResolvedDbPath, ";LANGID=0x0409;CP=1252;COUNTRY=0")
        Write-Host "==> Created new empty database: $ResolvedDbPath" -ForegroundColor Cyan
    } else {
        $db = $dao.OpenDatabase($ResolvedDbPath)
    }

    if ($Mode -eq "Rebuild") {
        Write-Host "==> Running 00_drop_tables.sql (dropping existing project tables)..." -ForegroundColor Cyan
        $dropStmts = Get-NamedSqlStatements (Join-Path $SqlDir "00_drop_tables.sql")
        foreach ($item in $dropStmts) {
            if ($item.Sql -match 'DROP\s+TABLE\s+(\w+)') {
                $tbl = $Matches[1]
                if (Test-TableExists -Db $db -TableName $tbl) {
                    $db.Execute($item.Sql, $dbFailOnError)
                    Write-Host "  Dropped table: $tbl"
                } else {
                    Write-Host "  Skipped (not found): $tbl" -ForegroundColor DarkGray
                }
            }
        }

        Write-Host "==> Running 01_create_tables.sql..." -ForegroundColor Cyan
        $createStmts = Get-NamedSqlStatements (Join-Path $SqlDir "01_create_tables.sql")
        foreach ($item in $createStmts) {
            $db.Execute($item.Sql, $dbFailOnError)
            if ($item.Sql -match 'CREATE\s+TABLE\s+(\w+)') {
                Write-Host "  Created table: $($Matches[1])"
            }
        }

        Write-Host "==> Applying MS Access Validation Rules..." -ForegroundColor Cyan
        Apply-ValidationRules -Db $db
    }

    if ($Mode -eq "ApplyRules") {
        Write-Host "==> Applying MS Access Validation Rules..." -ForegroundColor Cyan
        Apply-ValidationRules -Db $db
    }

    if ($Mode -eq "Rebuild" -or $Mode -eq "SeedOnly") {
        Write-Host "==> Running 02_seed_data.sql (Mode: $Mode)..." -ForegroundColor Cyan
        $seedStmts = Get-NamedSqlStatements (Join-Path $SqlDir "02_seed_data.sql")
        $inserted = 0
        $skipped  = 0

        foreach ($item in $seedStmts) {
            try {
                $db.Execute($item.Sql, $dbFailOnError)
                $inserted++
            } catch {
                $msg = $_.Exception.Message
                if ($Mode -eq "SeedOnly" -and ($msg -match 'duplicate|yinelenen|3022')) {
                    $skipped++
                } else {
                    throw "Failed executing statement ($($item.Name)):`n$($item.Sql)`nError: $msg"
                }
            }
        }
        Write-Host "  Seed complete: $inserted inserted, $skipped skipped (already present)." -ForegroundColor Green
    }

    if ($Mode -eq "SaveQueries" -or ($Mode -eq "Rebuild" -and $CleanQueries)) {
        Write-Host "==> Syncing MS Access Saved Queries..." -ForegroundColor Cyan
        Sync-SavedQueries -Db $db -Clean:$CleanQueries
    }

    Write-Host "`n==> Current Database Summary:" -ForegroundColor Cyan
    foreach ($t in $db.TableDefs) {
        if (-not $t.Name.StartsWith("MSys")) {
            $rs = $db.OpenRecordset("SELECT COUNT(*) AS cnt FROM [" + $t.Name + "]")
            $cnt = $rs.Fields.Item("cnt").Value
            $rs.Close()
            Write-Host ("  {0,-22} {1,3} rows" -f $t.Name, $cnt)
        }
    }

    $qCount = 0
    foreach ($q in $db.QueryDefs) {
        if (-not $q.Name.StartsWith("~")) { $qCount++ }
    }
    Write-Host ("  {0,-22} {1,3} queries" -f "Saved QueryDefs:", $qCount)
}
finally {
    if ($db  -ne $null) { $db.Close(); [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($db) }
    if ($dao -ne $null) { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($dao) }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
