# Sayori Persona

## Development Shell

```sh
nix develop
```

## Architecture Diagrams

[Architecture overview](docs/architecture/README.md) · [Hermes integration decisions](docs/adr/0015-hermes-reuse-boundaries.md)

```sh
nix develop -c ./scripts/render-diagrams
```

With a custom output directory:

```sh
nix develop -c ./scripts/render-diagrams /tmp/sayori-preview
```
