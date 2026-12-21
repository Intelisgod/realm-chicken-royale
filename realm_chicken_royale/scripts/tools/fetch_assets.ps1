$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectDir = Split-Path -Parent (Split-Path -Parent $scriptDir)
$modelsDir = Join-Path $projectDir "assets\models"

$downloads = @(
    # Characters (KayKit Adventurers CC0)
    @{
        Dir = "characters"
        Base = "https://raw.githubusercontent.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0/main/addons/kaykit_character_pack_adventures/Characters/gltf"
        Files = @(
            @{ Src = "Knight.glb"; Dst = "Knight.glb" },
            @{ Src = "Mage.glb"; Dst = "Mage.glb" },
            @{ Src = "Rogue_Hooded.glb"; Dst = "Rogue_Hooded.glb" },
            @{ Src = "Barbarian.glb"; Dst = "Barbarian.glb" }
        )
    },
    # Mounts (Quaternius Animals CC0)
    @{
        Dir = "mounts"
        Base = "https://raw.githubusercontent.com/trebeljahr/quaternius-showcase/main/public/glb/animals_pack"
        Files = @(
            @{ Src = "Horse.glb"; Dst = "Horse.glb" },
            @{ Src = "Horse_White.glb"; Dst = "Horse_White.glb" }
        )
    },
    # Medieval Village & Forge Buildings (Quaternius CC0)
    @{
        Dir = "village"
        Base = "https://raw.githubusercontent.com/trebeljahr/quaternius-showcase/main/public/glb/medieval_village_pack"
        Files = @(
            @{ Src = "Blacksmith.glb"; Dst = "Blacksmith.glb" },
            @{ Src = "Bonfire_Lit.glb"; Dst = "Bonfire_Lit.glb" },
            @{ Src = "House_1.glb"; Dst = "House_1.glb" },
            @{ Src = "House_2.glb"; Dst = "House_2.glb" },
            @{ Src = "House_3.glb"; Dst = "House_3.glb" },
            @{ Src = "Inn.glb"; Dst = "Inn.glb" },
            @{ Src = "Bell_Tower.glb"; Dst = "Bell_Tower.glb" },
            @{ Src = "Mill.glb"; Dst = "Mill.glb" },
            @{ Src = "Stable.glb"; Dst = "Stable.glb" },
            @{ Src = "Well.glb"; Dst = "Well.glb" },
            @{ Src = "MarketStand_1.glb"; Dst = "MarketStand_1.glb" },
            @{ Src = "Cart.glb"; Dst = "Cart.glb" },
            @{ Src = "Barrel.glb"; Dst = "Barrel.glb" },
            @{ Src = "Crate.glb"; Dst = "Crate.glb" },
            @{ Src = "Fence.glb"; Dst = "Fence.glb" },
            @{ Src = "Rock_1.glb"; Dst = "Rock_1.glb" },
            @{ Src = "Rock_2.glb"; Dst = "Rock_2.glb" },
            @{ Src = "Rock_3.glb"; Dst = "Rock_3.glb" }
        )
    },
    # Stylized Nature (Quaternius CC0)
    @{
        Dir = "nature"
        Base = "https://raw.githubusercontent.com/trebeljahr/quaternius-showcase/main/public/glb/nature_pack"
        Files = @(
            @{ Src = "CommonTree_1.glb"; Dst = "CommonTree_1.glb" },
            @{ Src = "CommonTree_2.glb"; Dst = "CommonTree_2.glb" },
            @{ Src = "CommonTree_3.glb"; Dst = "CommonTree_3.glb" },
            @{ Src = "CommonTree_Autumn_1.glb"; Dst = "CommonTree_Autumn_1.glb" },
            @{ Src = "CommonTree_Autumn_2.glb"; Dst = "CommonTree_Autumn_2.glb" },
            @{ Src = "BirchTree_1.glb"; Dst = "BirchTree_1.glb" },
            @{ Src = "BirchTree_2.glb"; Dst = "BirchTree_2.glb" },
            @{ Src = "Bush_1.glb"; Dst = "Bush_1.glb" },
            @{ Src = "BushBerries_1.glb"; Dst = "BushBerries_1.glb" }
        )
    },
    # Chests, Potions & Banners (KayKit Dungeon Remastered CC0)
    @{
        Dir = "props"
        Base = "https://raw.githubusercontent.com/KayKit-Game-Assets/KayKit-Dungeon-Remastered-1.0/main/addons/kaykit_dungeon_remastered/Assets/gltf"
        Files = @(
            @{ Src = "chest.glb"; Dst = "chest.glb" },
            @{ Src = "chest_gold.glb"; Dst = "chest_gold.glb" },
            @{ Src = "bottle_A_green.gltf.glb"; Dst = "bottle_A_green.glb" },
            @{ Src = "torch_lit.gltf.glb"; Dst = "torch_lit.glb" },
            @{ Src = "banner_blue.gltf.glb"; Dst = "banner_blue.glb" },
            @{ Src = "banner_red.gltf.glb"; Dst = "banner_red.glb" },
            @{ Src = "pillar_decorated.gltf.glb"; Dst = "pillar_decorated.glb" }
        )
    },
    # Female Stylized Humanoid Heroes (Quaternius modular_women CC0)
    @{
        Dir = "heroes_female"
        Base = "https://raw.githubusercontent.com/trebeljahr/quaternius-showcase/main/public/glb/modular_women"
        Files = @(
            @{ Src = "Medieval.glb"; Dst = "Medieval.glb" },
            @{ Src = "Witch.glb"; Dst = "Witch.glb" },
            @{ Src = "Punk.glb"; Dst = "Punk.glb" },
            @{ Src = "Adventurer.glb"; Dst = "Adventurer.glb" },
            @{ Src = "Formal.glb"; Dst = "Formal.glb" },
            @{ Src = "Soldier.glb"; Dst = "Soldier.glb" },
            @{ Src = "SciFi.glb"; Dst = "SciFi.glb" }
        )
    },
    # Male Stylized Humanoid Heroes (Quaternius modular_men CC0)
    @{
        Dir = "heroes_male"
        Base = "https://raw.githubusercontent.com/trebeljahr/quaternius-showcase/main/public/glb/modular_men"
        Files = @(
            @{ Src = "King.glb"; Dst = "King.glb" },
            @{ Src = "Adventurer.glb"; Dst = "Adventurer.glb" },
            @{ Src = "Punk.glb"; Dst = "Punk.glb" },
            @{ Src = "Suit.glb"; Dst = "Suit.glb" },
            @{ Src = "Swat.glb"; Dst = "Swat.glb" }
        )
    },
    # Male Full Armored Knight (Quaternius single_knight_pack CC0)
    @{
        Dir = "heroes_male"
        Base = "https://raw.githubusercontent.com/trebeljahr/quaternius-showcase/main/public/glb/single_knight_pack"
        Files = @(
            @{ Src = "KnightCharacter.glb"; Dst = "KnightCharacter.glb" }
        )
    }
)

function Test-ValidGlb([string]$path) {
    if (-not (Test-Path $path)) { return $false }
    $info = Get-Item $path
    if ($info.Length -lt 1024) { return $false }
    $bytes = [System.IO.File]::ReadAllBytes($path)
    if ($bytes.Length -lt 4) { return $false }
    return ($bytes[0] -eq 0x67 -and $bytes[1] -eq 0x6C -and $bytes[2] -eq 0x54 -and $bytes[3] -eq 0x46)
}

$total = 0
$skipped = 0
foreach ($group in $downloads) {
    $targetDir = Join-Path $modelsDir $group.Dir
    New-Item -ItemType Directory -Force -Path $targetDir | Out-Null
    foreach ($f in $group.Files) {
        $dstPath = Join-Path $targetDir $f.Dst
        $total++
        if (Test-ValidGlb $dstPath) {
            $skipped++
            continue
        }
        $url = "$($group.Base)/$($f.Src)"
        Write-Host "Downloading $($group.Dir)/$($f.Dst)..."
        Invoke-WebRequest -Uri $url -OutFile $dstPath -UseBasicParsing
        if (-not (Test-ValidGlb $dstPath)) {
            throw "Downloaded file failed GLB validation (>5KB and glTF magic): $dstPath from $url"
        }
    }
}

Write-Host "Asset fetch complete: $total total GLBs verified ($skipped cached)."
