#!/bin/sh


name="object_stacker_v1.0.0.zip"


echo "! EXPORTING ADD-ON !"

pytest

if [ ! -d "output/" ]; then
  echo "! NO OUTPUT DIR FOUND, CREATING ONE... !"
  mkdir "output/"
fi

zip -r "output/$name" "src/" -x "*__pycache__*" -x "*.pyc" -x "*.git*"

echo "! FINISHED IN output/ !"


