# E9: V6 hist_file, dem histogram tu file lon hon bo nho trong, chay truc tiep tren Windows (MSYS2 GCC).
#   powershell -ExecutionPolicy Bypass -File scripts\run_e9.ps1 -Bench <hist_bench.exe> -Data <file.bin>
# Ra: results/raw/E9_<gio>.csv        doi so thread, khoi 2^20 phan tu
#     results/raw/E9K_b<k>_<gio>.csv  16 thread, khoi 2^k phan tu
#     results/raw/E9_<gio>.env.json   cau hinh may + RAM cao nhat, so byte doc that tu o dia moi cau hinh
param([Parameter(Mandatory)][string]$Bench, [Parameter(Mandatory)][string]$Data,
      [int]$Bins = 256, [int]$Runs = 7, [int[]]$Threads = @(1,2,4,8,16,20), [int[]]$BlockLog2 = @(14,16,18,22))
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$raw = Join-Path $root 'results\raw'
$letter = (Resolve-Path $Data).Path.Substring(0,1)
$env:OMP_DYNAMIC = 'false'
$header = 'timestamp,host,kernel,variant,n,bins,dist,threads,schedule,run,t_io,t_conv,t_init,t_compute,t_merge,t_total,checksum,ok'

function Get-DiskReadBytes {
    [double](Get-CimInstance Win32_PerfRawData_PerfDisk_LogicalDisk -Filter "Name='${letter}:'").DiskReadBytesPersec
}
# Chay mot cau hinh, noi ket qua vao $csv, tra ve so do phu
function Invoke-Config($t, $k, $csv) {
    $tmp = [IO.Path]::GetTempFileName()
    $d0 = Get-DiskReadBytes
    $p = Start-Process $Bench -NoNewWindow -PassThru -RedirectStandardOutput $tmp -ArgumentList `
        "--stream `"$Data`" --bins $Bins --threads $t --runs $Runs --block $([math]::Pow(2,$k)) --no-header"
    $null = $p.Handle; $peak = 0
    while (-not $p.HasExited) {
        try { $p.Refresh(); $peak = [math]::Max($peak, $p.PeakWorkingSet64) } catch {}
        Start-Sleep -Milliseconds 100
    }
    $p.WaitForExit()
    if ($p.ExitCode -ne 0) { throw "hist_bench loi, T=$t block=2^$k" }
    if (-not (Test-Path $csv)) { [IO.File]::WriteAllText($csv, "$header`n") }
    [IO.File]::AppendAllText($csv, ((Get-Content $tmp) -join "`n").TrimEnd() + "`n")
    # $Runs lan do + 1 khoi dong + 1 lan doc tao dap an
    $pct = 100 * ((Get-DiskReadBytes) - $d0) / (($Runs + 2) * (Get-Item $Data).Length)
    $r = [ordered]@{ threads = $t; block_log2 = $k; peak_ram_mib = [math]::Round($peak/1MB,1)
                     disk_read_pct = [math]::Round($pct,1) }
    Write-Host ($r | ConvertTo-Json -Compress)
    $r
}

$os = Get-CimInstance Win32_OperatingSystem
$cpu = Get-CimInstance Win32_Processor
$disk = Get-Partition -DriveLetter $letter | Get-Disk
$bat = Get-CimInstance Win32_Battery | Select-Object -First 1
$ram = @(Get-CimInstance Win32_PhysicalMemory)
$info = [ordered]@{
    experiment = 'E9'; started = (Get-Date).ToString('s')
    cpu = $cpu.Name.Trim(); cores = $cpu.NumberOfCores; logical = $cpu.NumberOfLogicalProcessors
    l2_kib = $cpu.L2CacheSize; l3_kib = $cpu.L3CacheSize
    ram_gib = [math]::Round($os.TotalVisibleMemorySize/1MB,2); ram_free_gib = [math]::Round($os.FreePhysicalMemory/1MB,2)
    ram_modules = $ram.Count; ram_mts = $ram[0].ConfiguredClockSpeed
    disk = $disk.FriendlyName; disk_bus = "$($disk.BusType)"; filesystem = (Get-Volume $letter).FileSystem
    os = "$($os.Caption) $($os.Version)"; power_plan = (powercfg /getactivescheme) -join ' '
    on_ac = $(if ($bat) { $bat.BatteryStatus -ne 1 } else { $null })
    gcc = (gcc --version | Select-Object -First 1); cflags = '-std=c11 -O3 -march=native -fopenmp -Wall -Wextra'
    omp = 'OMP_DYNAMIC=false; MinGW libgomp khong ghim thread vao loi'
    commit = (git -C $root rev-parse --short HEAD); dirty = [bool](git -C $root status --porcelain -- src include apps)
    hist_file_blob = (git -C $root hash-object src/hist/hist_file.c)
    data_bytes = (Get-Item $Data).Length; bins = $Bins; runs = $Runs
}
$cfg = @()
foreach ($t in $Threads)   { $cfg += Invoke-Config $t 20 (Join-Path $raw "E9_$stamp.csv") }
foreach ($k in $BlockLog2) { $cfg += Invoke-Config 16 $k (Join-Path $raw "E9K_b${k}_$stamp.csv") }
$info.ram_free_end_gib = [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,2)
$info.finished = (Get-Date).ToString('s'); $info.configs = $cfg
[IO.File]::WriteAllText((Join-Path $raw "E9_$stamp.env.json"), ($info | ConvertTo-Json -Depth 4).Replace("`r`n","`n") + "`n")
Write-Host "xong: $stamp"
