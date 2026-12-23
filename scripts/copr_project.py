#!/bin/env python3
from collections import namedtuple

from copr.v3 import Client
from packages import packagelist, thirdparty_packages_dict

GITHUB_URL = "https://github.com/RelativeSure/autocopr"

# COPR API Client
client = Client.create_from_config_file()


def thirdparty_pkgs():
    # Define the namedtuple
    Package = namedtuple("Git_package", ["name", "source_dict"])
    package_list = []

    thirdparty_pkgs_array = [
        Package(name=pkg["name"], source_dict=pkg["source_dict"])
        for pkg in thirdparty_packages_dict()["packages"]
    ]

    for pkg in thirdparty_pkgs_array:
        package_list.append((pkg.name, pkg.source_dict["clone_url"]))
    return package_list


def main():
    package_array = packagelist()

    thirdparty_package_array = thirdparty_pkgs()

    readme_content = """This COPR repo is for personal and work use.

Please go ahead and use this copr repo, be aware that the repo might be abandoned at any point.

Feel free to create a GitHub issue if there's any issues with the packages.

The following packages are installed from a 3rd party source than the autocopr repo.

"""

    for name, url in thirdparty_package_array:
        readme_content += f"**`{name}`** ( [Source]({url}) )\n\n"

    readme_content += "### **List of packages from relativesure/autocopr github repo**\n"

    for name, url, version in package_array:
        print(f"Name: {name} URL: {url} Version: {version}")
        readme_content += (
            f"**`{name}`** ( [Spec]({GITHUB_URL}/blob/master/{name}.spec) | [Upstream]({url}) )\n\n"
        )

    instructions_content = """### **Enable COPR repo**
$`sudo dnf copr enable relativesure/all-packages`


### **Install all packages**
$`sudo dnf install"""
    for name, url, version in package_array:
        print(f"Name: {name} URL: {url} Version: {version}")
        instructions_content += f" {name}"

    for name, _ in thirdparty_package_array:
        instructions_content += f" {name}"

    instructions_content += "`"

    client.project_proxy.edit(
        "relativesure",
        "all-packages",
        # chroots are left out on purpose: COPR disables any that are not listed
        description=readme_content,
        instructions=instructions_content,
        homepage=GITHUB_URL,
        unlisted_on_hp=False,
        enable_net=True,
        follow_fedora_branching=True,
    )


if __name__ == "__main__":
    main()
