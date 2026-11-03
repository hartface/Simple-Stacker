#!/bin/bash

project_name="object_stacker"
version=5.2
pth="$(pwd)/src"

echo "! SETTING UP DEV ENVIRONMENT !"

if [[ ! -e "$HOME/.config/blender/${version}/extensions/user_default/${project_name}" ]]; then
  echo "! CREATING SYMLINK !"
  ln -s "$pth" "$HOME/.config/blender/${version}/extensions/user_default/${project_name}"
else
  echo "! SYMLINK EXISTS !"
fi

source venv/bin/activate
echo "! SETUP FINISHED !"
