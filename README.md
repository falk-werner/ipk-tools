# IPK Tools

This repository contains a collection of tools to create and handle IPK packages.

## Tools

- `ipk_create.py`: Creates an IPK file from filesystem.
- `ipk_repack.sh`: Creates am IPK file from an already installed package.
- `ipk_info.py`: Prints information about an IPK file.
- `ipk_extract.py`: Extracts an package.

## ipk_repack.sh

Creates am IPK file from an already installed package.

### Usage

````
./extract-ipk <package>
````

This will create a file named `<package>.ipk` in current working directory.

The IPK contains all files related to the package as well as all necessary pre- and post scripts to install or remove it.

### Caveats

Some uses cases will not work with the script in its current form:
- empty directories will get lost
- some meta data will get lost (depending on your OPKG configuration)
- special files (e.g. dev nodes) may get lost (unless they are created in preinst or postinst scripts)
- OPKG info path is hard coded to `/var/lib/opkg/info`

## References

- https://web.archive.org/web/20100823030002/http://www.handhelds.org/moin/moin.cgi/Ipkg
- https://openwrt.org/docs/guide-user/additional-software/opkg
