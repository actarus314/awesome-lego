# Image of the build of the fuzz targets (ClusterFuzzLite, workflow Fuzzing): OSS-Fuzz's Python builder, which brings
# Python, Atheris and PyInstaller; the scripts use the standard library only, so nothing else is installed.
# Pinned by digest; the image is rebuilt upstream every day, and Renovate renews the digest once a month (renovate.json).
FROM gcr.io/oss-fuzz-base/base-builder-python:v1@sha256:555fd42d9373f7ca4b3dcc1f2f7c7e38b77c614ebe34a127967e08d83d7f6fae
COPY . $SRC/awesome-lego
WORKDIR $SRC/awesome-lego
COPY .clusterfuzzlite/build.sh $SRC/
