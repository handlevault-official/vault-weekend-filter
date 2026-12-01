unzip -o vault-schedule-auto-filter.zip
cd vault-schedule-auto-filter

git init -b main
git add .
git commit -m "Add Sesame gray vacation banner to README for handlevault-official"
git remote add origin https://github.com/handlevault-official/vault-weekend-filter.git || git remote set-url origin https://github.com/handlevault-official/vault-weekend-filter.git
git push -u origin main
