# aDXC Demo 2.0.0-rc1

`adxc-demo` is a simple, reusable, profile-driven middleware operations toolkit.

Core model:

```text
Template
  -> Profile
  -> Operations
  -> Command | Script | None
```

The customer demo focuses on IBM MQ Multi-Instance Queue Manager operations, but
the design is intentionally reusable for other middleware and infrastructure
objects.

## Main commands

```bash
adxc
adxc-admin
adxc-cmd
adxc-help
```

## Install

```bash
mkdir -p /opt/adxc
tar -xzf adxc-demo-2.0.0-rc1.tar.gz -C /opt/adxc
cd /opt/adxc
./install.sh --help
./install.sh
./install.sh --verify
```

## Documentation

Start here:

```text
docs/README.md
```
