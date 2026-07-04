#!/bin/bash

for file in *.HEIC; do
  convert "$file" "${file%.heic}.jpg"
done
