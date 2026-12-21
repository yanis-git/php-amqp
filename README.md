# PHP AMQP Docker images

`yanisdocaxess/php-amqp` provides PHP-FPM images with the `amqp` and `imagick`
extensions preinstalled, plus commonly used PHP extensions and command-line tools.
It is intended as a small base image for applications that need RabbitMQ/AMQP
support and ImageMagick processing.

## Tags and platforms

The published PHP tags are `8.3`, `8.4`, `8.5`, and `8.6`. Each tag is built
for `linux/amd64` and `linux/arm64`.

```sh
docker pull yanisdocaxess/php-amqp:8.4
docker run --rm yanisdocaxess/php-amqp:8.4 php -v
```

## Included software

PHP extensions: `amqp`, `imagick`, `bcmath`, `exif`, `gd`, `intl`, `mbstring`, `pdo_mysql`,
and `zip`.

PHP 8.6 explicitly builds `mbstring` with Oniguruma to preserve the extension
available in the older official PHP base images.

`amqp` and `imagick` are compiled from version-pinned GitHub source archives
using `docker-php-ext-install`, without contacting PECL. Their versions are
controlled by the `AMQP_VERSION` and `IMAGICK_VERSION` build arguments.

The PHP 8.6 variant backports compatibility changes to these tagged sources:
[AMQP's PHP 8.6 fix](https://github.com/php-amqp/php-amqp/pull/643) (still an
open pull request) and [Imagick's `offsetof` fix](https://github.com/Imagick/imagick/commit/b580a705e2c879924bfaee2e1ed3a93c9cb3fcfb).
These replace APIs removed in PHP 8.6; the older PHP variants keep their sources
unchanged.

The images also include Composer and the following OS tools: `curl`, `git`,
`zip`, `unzip`, ImageMagick, `webp`, and Poppler utilities.

GD is configured with FreeType, JPEG, WebP, and AVIF support using the
libraries available in the underlying official PHP image.

## AMQP verification

This confirms that the PHP AMQP extension is loaded; it does not connect to a
broker:

```sh
docker run --rm yanisdocaxess/php-amqp:8.4 \
  php -r 'echo extension_loaded("amqp") ? "amqp loaded\n" : "amqp missing\n";'
```

To use an AMQP broker from an application, configure the connection settings
for the broker reachable from the container; no broker is bundled in this
image.

## Building locally

Build a particular PHP variant from the repository root:

```sh
docker build -t php-amqp:8.4 ./8.4
docker run --rm php-amqp:8.4 php -m
```

For a multi-platform build without publishing, use Buildx with an OCI archive
output:

```sh
docker buildx build --platform linux/amd64,linux/arm64 \
  --output type=oci,dest=php-amqp-8.4.oci ./8.4
```

## Releases and maintenance

Pushing to the repository's `main` branch triggers one multi-platform Docker
Hub publication per supported PHP tag. The same four images are rebuilt and
published every Monday, with the build cache disabled and base images pulled
again so that APT packages are refreshed. A publication can also be
started manually with the `Validate and publish Docker images` workflow. Pull
requests only build and smoke-test the images; they do not authenticate to
Docker Hub or push images.

The official PHP base images, Composer, and GitHub Actions are pinned to immutable
references. Dependabot checks Docker images daily at 01:00 UTC and GitHub Actions weekly.

- PHP `8.3`, `8.4`, `8.5`, and `8.6` remain separate product lines. Each
  Dockerfile pins an exact PHP patch tag and its multi-platform digest.
  Dependabot proposes patch releases and digest refreshes within each line.
- Composer and GitHub Actions receive minor and patch updates within their
  current major versions.

Dependabot pull requests are squash-merged automatically after all four image
builds and smoke tests pass. The workflow checks signed bot commits and accepts
only changes to pinned image references or existing GitHub Action versions.
Publication is dispatched explicitly after a merge.
Review and publish other updates promptly when security fixes are needed—these
images do not by themselves guarantee that all downstream dependencies or
deployed containers are current or vulnerability-free.
