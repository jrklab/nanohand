# Verify the image download

The SHA-256 hash for hamsa_v2.zip is the following: 

`b86ed9d36f708b11071ce597aab4d110126f636d5340df2167a3e313b33a6442`

Verify that one of the following commands gives you the same hash.

## Linux

`sha256sum /path/to/image`

## MacOS

`shasum -a 512 /path/to/image`

## Windows

`certUtil -hashfile C:\path\to\image SHA256`
