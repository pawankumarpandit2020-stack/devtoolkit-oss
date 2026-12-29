# Quick start

Install Python 3.11 or later and install DevToolkit OSS from a checkout:

```sh
git clone https://github.com/pawankumarpandit2020-stack/devtoolkit-oss.git
cd devtoolkit-oss
python -m pip install .
```

Check the current directory or a public GitHub repository:

```sh
devtoolkit analyze .
devtoolkit report pallets/flask --format json --output flask.json
```

Generate a starter README:

```sh
devtoolkit readme --type python --name cool-library \
  --description "A small Python library" --output README.generated.md
```

Inspect metadata without running project code:

```sh
devtoolkit license .
devtoolkit dependencies owner/repo --format json
```

For private repositories, export `GITHUB_TOKEN` or `GH_TOKEN` in the environment. Public repository analysis does not require authentication. Do not paste a token into a command argument or report.
