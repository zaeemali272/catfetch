# catfetch

Animated ASCII cat system fetch for Zenith OS (NixOS & Arch Linux), powered by `fastfetch`.

## Features
- **Animated ASCII Cats:** Plays a multi-frame ASCII cat animation (`sit`, `loaf`, `play`, or `random`) in-place on terminal launch, with `--static` for instant output.
- **Compact Card Layout:** Framed `╭─` / `│` / `╰─` card with sleek `━─` resource bars for RAM, Disk, and Battery, and 8 colored cat icons (`󰄛`) at the bottom.
- **Zenith Theme Sync:** Automatically reads `primary` and `tertiary` colors from `~/.config/hypr/scheme/current.lua`.
- **Portable:** Distro- and hardware-agnostic (works on NixOS, Arch, Intel, AMD, ARM, and VMs).

## Usage
```bash
catfetch                 # Animated random cat
catfetch --cat loaf      # Cozy loafing cat
catfetch --cat play      # Playful waving/pouncing cat
catfetch --static        # No animation
```

## Installation
### Arch / Generic Linux
```bash
./install.sh
```

### NixOS (Flake)
Add `catfetch.url = "github:zaeemali272/catfetch";` to your flake inputs and include `inputs.catfetch.packages.${pkgs.system}.default` in your packages.
