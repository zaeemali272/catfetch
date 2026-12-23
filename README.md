# catfetch

<p align="center">
  <img src="assets/cats.svg" alt="catfetch — Maine Coon, Siamese, Calico and Ginger Tabby on NixOS" width="100%">
</p>

Animated pixel-art cat system fetch for Zenith OS (NixOS & Arch Linux), powered by `fastfetch`.

## Features
- **25 cat breeds:** Persian, Maine Coon, Siamese, Ginger Tabby, Tuxedo and Calico, plus British Shorthair, Scottish Fold, Bengal, Ragdoll, Sphynx, Russian Blue, Norwegian Forest, Abyssinian, Burmese, Devon Rex, Manx, Turkish Van, Savannah, Himalayan, Tonkinese, Balinese, Cornish Rex, Birman and Ocicat — each recoloured from the original hand-drawn template with its own coat colours and pattern.
- **Animated:** a short ear-twitch / tail-lift animation plays in place on terminal launch, with `--static` for instant output. Every breed ships 4 frames (idle, twitch, blink, yawn) at a fixed 32-column width, with the breed name centred under the art.
- **Compact panel:** OS, host, kernel, uptime, shell, WM, terminal, CPU, GPU, and `━─` resource bars for memory, disk and battery, with a small cat palette row at the bottom.
- **Portable:** distro- and hardware-agnostic (works on NixOS, Arch, Intel, AMD, ARM, and VMs).

<p align="center">
  <img src="assets/all-breeds.svg" alt="All 25 catfetch breeds" width="100%">
</p>

## Usage
```bash
catfetch                          # Animated random cat
catfetch --cat bengal             # A specific breed
catfetch --cat "British Shorthair"  # Names are forgiving about case/spaces
catfetch --list-cats              # List every breed
catfetch --static                 # No animation
CATFETCH_CAT=sphynx catfetch      # Pick a breed via the environment
```

## Installation
### Arch / Generic Linux
```bash
./install.sh
```

### NixOS (Flake)
Add `catfetch.url = "github:zaeemali272/catfetch";` to your flake inputs and include `inputs.catfetch.packages.${pkgs.system}.default` in your packages.

## Development
The newer breeds are generated, not hand-drawn:

```bash
python3 tools/generate_cats.py   # regenerate the generated breeds' frames
python3 tests/test_breeds.py     # frame geometry + config alignment checks
```

`tools/generate_cats.py` recolours the original ginger template frames
per breed -- same shape, outline, eyes and animation, only coat colours and
a subtle pattern change -- so a new breed is a palette entry rather than 4
hand-edited frame files. The original six breeds' frames are hand-drawn and
are not touched by the generator.
