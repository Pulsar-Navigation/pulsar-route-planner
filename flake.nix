{
  description = "pulsar-route-planner dev environment";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      systems = [ "aarch64-darwin" "x86_64-darwin" "x86_64-linux" "aarch64-linux" ];
      forAll = f: nixpkgs.lib.genAttrs systems (s: f nixpkgs.legacyPackages.${s});
    in {
      devShells = forAll (pkgs: {
        default = pkgs.mkShell {
          packages = [
            (pkgs.python312.withPackages (ps: with ps; [
              astropy numpy scipy matplotlib pytest
            ]))
            pkgs.ruff
            pkgs.uv
          ];

          # psrqpy is not in nixpkgs, so the project's Python packages live in a
          # uv-managed .venv. It is created on first entry and refreshed when
          # pyproject.toml changes. Delete .venv to rebuild it from scratch.
          shellHook = ''
            export UV_PYTHON_DOWNLOADS=never
            if [ -f pyproject.toml ]; then
              if [ ! -x .venv/bin/python ]; then
                uv venv --quiet --python "$(command -v python)" .venv
              fi
              if [ ! -f .venv/.installed ] || [ pyproject.toml -nt .venv/.installed ]; then
                uv pip install --quiet --python .venv/bin/python -e ".[dev]" \
                  && touch .venv/.installed
              fi
              source .venv/bin/activate
            fi
          '';
        };
      });
    };
}