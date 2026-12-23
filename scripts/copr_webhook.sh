#!/bin/bash
# Start COPR builds through the project's custom webhook.
# Usage: COPR_WEBHOOK=<url> copr_webhook.sh <package>...
#        COPR_WEBHOOK=<url> copr_webhook.sh --changed <base> <head>
set -uo pipefail

if [ -z "${COPR_WEBHOOK:-}" ]; then
    echo "::error::COPR_WEBHOOK is empty. Set the WEBHOOK_URL repository secret." >&2
    exit 1
fi

if [ "${1:-}" = "--changed" ]; then
    files=$(git diff --name-only --diff-filter=d "$2" "$3" -- '*.spec') || exit 1
    packages=()
    for file in $files; do
        packages+=("$(basename "$file" .spec)")
    done
else
    packages=("$@")
fi

if [ "${#packages[@]}" -eq 0 ]; then
    echo "No changed specs, nothing to build."
    exit 0
fi

failed=0
for package in "${packages[@]}"; do
    if [[ ! "$package" =~ ^[A-Za-z0-9._+-]+$ ]]; then
        echo "::error::Invalid package name: $package"
        failed=1
        continue
    fi
    # Not retried on HTTP errors, since a repeated POST could start a second build
    if build=$(curl --silent --show-error --fail-with-body --max-time 60 \
        -X POST "${COPR_WEBHOOK%/}/$package/"); then
        echo "$package: started build $build"
    else
        echo "::error::$package: COPR did not accept the build"
        failed=1
    fi
done
exit "$failed"
