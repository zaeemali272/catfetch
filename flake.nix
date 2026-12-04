{
  description = "Catfetch - Animated ASCII cat system fetch for Zenith OS";

  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs/nixos-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      packages = forAllSystems (pkgs:
        let
          catfetch = pkgs.stdenv.mkDerivation {
            pname = "catfetch";
            version = "0.1.0";
            src = ./.;

            nativeBuildInputs = [ pkgs.makeWrapper ];

            installPhase = ''
              mkdir -p $out/bin $out/share/catfetch $out/share/fish/vendor_conf.d
              cp bin/catfetch $out/bin/catfetch
              chmod +x $out/bin/catfetch
              cp config/config.jsonc $out/share/catfetch/
              cp -r cats $out/share/catfetch/cats
              cp shell/catfetch.fish $out/share/fish/vendor_conf.d/catfetch.fish

              wrapProgram $out/bin/catfetch \
                --prefix PATH : ${pkgs.lib.makeBinPath [ pkgs.fastfetch pkgs.coreutils pkgs.gnused ]}
            '';

            meta = with pkgs.lib; {
              description = "Animated ASCII cat system fetch powered by fastfetch";
              license = licenses.mit;
              platforms = platforms.linux;
              mainProgram = "catfetch";
            };
          };
        in
        {
          default = catfetch;
          inherit catfetch;
        }
      );

      overlays.default = final: prev: {
        catfetch = self.packages.${final.stdenv.hostPlatform.system}.default;
      };
    };
}
