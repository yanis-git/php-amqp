FROM composer:2.11.2@sha256:cd3a90dc5624c59a2f9ddf80dad08569f06416db31de519024f249d63bca554b AS composer
# PHP 8.6.0
FROM php:8.6-fpm@sha256:df9ead21fc3a43c80587a5461db3b859b0f6e3effe5da33a22fc762d5d8a4364

ARG AMQP_VERSION=2.2.0
ARG IMAGICK_VERSION=3.8.1

# PHP 8.6 compatibility backports (keep tagged extension sources):
# https://github.com/php-amqp/php-amqp/pull/643 (INI APIs and offsetof)
# https://github.com/Imagick/imagick/commit/b580a705e2c879924bfaee2e1ed3a93c9cb3fcfb
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        curl git zip unzip imagemagick webp poppler-utils \
        libwebp-dev libavif-dev libonig-dev libicu-dev libpq-dev libzip-dev libpng-dev \
        libfreetype6-dev libjpeg62-turbo-dev librabbitmq-dev libssh-dev libmagickwand-dev; \
    docker-php-ext-configure gd --with-freetype --with-jpeg --with-webp --with-avif; \
    docker-php-source extract; \
    mkdir -p /usr/src/php/ext/amqp /usr/src/php/ext/imagick; \
    curl -fsSL --retry 3 "https://github.com/php-amqp/php-amqp/archive/refs/tags/v${AMQP_VERSION}.tar.gz" -o /tmp/amqp.tar.gz; \
    tar xzf /tmp/amqp.tar.gz -C /usr/src/php/ext/amqp --strip-components=1; \
    curl -fsSL --retry 3 "https://github.com/Imagick/imagick/archive/refs/tags/${IMAGICK_VERSION}.tar.gz" -o /tmp/imagick.tar.gz; \
    tar xzf /tmp/imagick.tar.gz -C /usr/src/php/ext/imagick --strip-components=1; \
    sed -i "s/@PACKAGE_VERSION@/${IMAGICK_VERSION}/g" /usr/src/php/ext/imagick/php_imagick.h; \
    sed -i -e 's/XtOffsetOf(/offsetof(/g' \
        -e 's/\bINI_INT(/zend_ini_long_literal(/g' \
        -e 's/\bINI_STR(/zend_ini_string_literal(/g' \
        -e 's/\bINI_FLT(/zend_ini_double_literal(/g' \
        /usr/src/php/ext/amqp/*.c /usr/src/php/ext/amqp/*.h; \
    sed -i 's/XtOffsetOf(/offsetof(/g' /usr/src/php/ext/imagick/*.c /usr/src/php/ext/imagick/*.h; \
    docker-php-ext-install -j"$(nproc)" amqp imagick bcmath pdo_mysql gd zip exif intl mbstring; \
    docker-php-source delete; \
    rm -f /tmp/amqp.tar.gz /tmp/imagick.tar.gz; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

COPY policy.xml /tmp/policy.xml
RUN set -eux; \
    imageMagickConfigDir="$(convert -list configure | awk '$1 == "CONFIGURE_PATH" { print $2; exit }' | cut -d: -f1)"; \
    cp /tmp/policy.xml "$imageMagickConfigDir/policy.xml"; \
    rm /tmp/policy.xml

COPY --from=composer /usr/bin/composer /usr/local/bin/composer
