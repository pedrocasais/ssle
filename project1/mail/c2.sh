#!/bin/sh

read -r INPUT_JSON

FROMMAIL=$(printf '%s' "$INPUT_JSON" | jq -r '.parameters.alert.data.frommail')
TOMAIL=$(printf '%s' "$INPUT_JSON" | jq -r '.parameters.alert.data.tomail')
echo "Email on HOLD. Possible maliciuos software attached. Use postcat -p to see. Email details: from:$FROMMAIL, to:$TOMAIL" | mail -s "Email on HOLD require attention" root@ssle
