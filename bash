unzip vault-schedule-auto-filter.zip
cd vault-schedule-auto-filter

# Halimbawa: i-edit ang config.json o src/schedule_filter.py sa editor mo
# nano config.json

git init
git branch -M main
git add .
git commit -m "Update Vault weekend filter, SHA-256 choice lock, and gitignore"

git remote add origin https://github.com/handlevault-official/vault-weekend-filter.git
git push -u origin main
