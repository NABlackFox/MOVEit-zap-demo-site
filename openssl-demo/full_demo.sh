#!/usr/bin/env sh
# OpenSSL client-side encryption demo, all steps in one script.
#
# Use it as a backup in class, or to check everything works before class.
# It pauses before each step (press Enter). Run with --no-pause to go straight through.
#
#   sh full_demo.sh              # step by step
#   sh full_demo.sh --no-pause   # quick self-test
#
# Commands follow the official OpenSSL manual (docs.openssl.org/3.5/man1/):
# openssl-enc, openssl-passphrase-options, openssl-rand, openssl-genpkey,
# openssl-pkey, openssl-pkeyutl, openssl-dgst. On Kali: man openssl-enc, etc.
#
# Needs: openssl, curl. Upload step needs ShareBox Upload running (sh run_upload.sh).
# If the site is not running, the script copies the file into server_uploads/ instead.
#
# The passphrase is passed with -pass so the script can run unattended.
# In the live demo, type the commands from OPENSSL_DEMO_GUIDE.md instead,
# so OpenSSL asks for the passphrase and nobody sees it on screen.

set -e
cd "$(dirname "$0")"
PAUSE=1; [ "$1" = "--no-pause" ] && PAUSE=0
URL="${SHAREBOX_URL:-http://127.0.0.1:5002}"
PASS="Correct-Horse-Battery-2026"     # made-up demo passphrase

step() {
  echo; echo "=================================================================="
  echo "  $1"; echo "=================================================================="
  [ $PAUSE -eq 1 ] && { printf "(press Enter) "; read _; }
  return 0
}

rm -rf work && mkdir -p work/sender work/receiver work/thief work/moveit_server server_uploads
cp sample/payroll_Q4.csv work/sender/

step "1. SENDER: the original file is readable"
cat work/sender/payroll_Q4.csv

step "2. SENDER: encrypt it with AES-256 before it leaves the computer"
echo "\$ openssl enc -aes-256-cbc -pbkdf2 -iter 100000 -salt -in payroll_Q4.csv -out payroll_Q4.csv.enc"
openssl enc -aes-256-cbc -pbkdf2 -iter 100000 -salt \
  -in work/sender/payroll_Q4.csv -out work/sender/payroll_Q4.csv.enc -pass pass:"$PASS"
ls -l work/sender

step "3. SENDER: upload ONLY the encrypted file to ShareBox"
if curl -s -o /dev/null "$URL/"; then
  curl -s -o /dev/null -F "file=@work/sender/payroll_Q4.csv.enc" "$URL/upload"
  echo "Uploaded to $URL  (refresh the page in the browser to see it)"
else
  echo "ShareBox Upload is not running, so copying into server_uploads/ instead."
  cp work/sender/payroll_Q4.csv.enc server_uploads/
fi
ls -l server_uploads

step "4. ATTACKER: break into the server and copy the stored file"
cp server_uploads/payroll_Q4.csv.enc work/thief/stolen.enc
echo "--- cat stolen.enc (only scrambled bytes) ---"
cat work/thief/stolen.enc | head -c 200 | tr -c '[:print:]\n' '?'; echo
echo "--- od (hex dump): first 8 bytes say Salted__, the rest is random-looking ---"
od -A x -t x1z -N 96 work/thief/stolen.enc
echo "--- grep for a name from the file ---"
grep -c "Jordan" work/thief/stolen.enc || echo "No match: the names are not in the stolen file."
echo "--- attacker guesses a password ---"
openssl enc -d -aes-256-cbc -pbkdf2 -iter 100000 -in work/thief/stolen.enc \
  -out work/thief/guess.csv -pass pass:password123 2>&1 | head -n 1 \
  || true
echo "(wrong password = 'bad decrypt' or garbage. The key was never on the server.)"

step "5. RECEIVER: download the file and decrypt it with the shared passphrase"
if curl -s -o /dev/null "$URL/"; then
  curl -s -o work/receiver/payroll_Q4.csv.enc "$URL/download/payroll_Q4.csv.enc"
else
  cp server_uploads/payroll_Q4.csv.enc work/receiver/
fi
echo "\$ openssl enc -d -aes-256-cbc -pbkdf2 -iter 100000 -in payroll_Q4.csv.enc -out payroll_Q4.csv"
openssl enc -d -aes-256-cbc -pbkdf2 -iter 100000 \
  -in work/receiver/payroll_Q4.csv.enc -out work/receiver/payroll_Q4.csv -pass pass:"$PASS"
cat work/receiver/payroll_Q4.csv
echo "--- same file as the sender's? ---"
openssl dgst -sha256 work/sender/payroll_Q4.csv work/receiver/payroll_Q4.csv

step "6. CONTRAST (MOVEit style): the SERVER encrypts, and keeps the key next to the data"
openssl rand -hex 32 > work/moveit_server/server_master.key
openssl enc -aes-256-cbc -pbkdf2 -salt -in sample/payroll_Q4.csv \
  -out work/moveit_server/payroll_Q4.csv.enc -pass file:work/moveit_server/server_master.key
ls -l work/moveit_server
echo "Attacker takes over the server and copies the WHOLE folder, key included..."
cp work/moveit_server/* work/thief/
openssl enc -d -aes-256-cbc -pbkdf2 -in work/thief/payroll_Q4.csv.enc \
  -pass file:work/thief/server_master.key
echo "(Readable. Encryption 'at rest' did not help, because the server held the key.)"

step "7. OPTIONAL: share the AES key safely with RSA (public-key crypto)"
cd work
echo "RECEIVER makes a key pair and publishes ONLY the public key:"
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out receiver/receiver_private.pem 2>/dev/null
openssl pkey -in receiver/receiver_private.pem -pubout -out receiver/receiver_public.pem
cp receiver/receiver_public.pem sender/
echo "SENDER makes a random AES key, encrypts the file with it, and locks the key with the public key:"
openssl rand -base64 32 > sender/file.key
openssl enc -aes-256-cbc -pbkdf2 -salt -in sender/payroll_Q4.csv -out sender/payroll_rsa.enc -pass file:sender/file.key
openssl pkeyutl -encrypt -pubin -inkey sender/receiver_public.pem \
  -pkeyopt rsa_padding_mode:oaep -in sender/file.key -out sender/file.key.enc
echo "Both .enc files go through ShareBox. Neither is readable on the server."
cp sender/payroll_rsa.enc sender/file.key.enc receiver/
echo "RECEIVER unlocks the AES key with the private key, then decrypts the file:"
openssl pkeyutl -decrypt -inkey receiver/receiver_private.pem \
  -pkeyopt rsa_padding_mode:oaep -in receiver/file.key.enc -out receiver/file.key
openssl enc -d -aes-256-cbc -pbkdf2 -in receiver/payroll_rsa.enc -pass file:receiver/file.key | head -n 3
cd ..

echo; echo "Demo finished. Run 'rm -rf work server_uploads/*' to reset."
