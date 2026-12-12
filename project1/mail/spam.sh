#!/bin/sh

read -r INPUT_JSON

FROMMAIL=$(printf '%s' "$INPUT_JSON" | jq -r '.parameters.alert.data.frommail')
grep -q "^$FROMMAIL" /etc/postfix/sender_access || printf '%s\n' "$FROMMAIL REJECT SPAM BLOCKED" >> /etc/postfix/sender_access
postmap /etc/postfix/sender_access
postqueue -j | jq -r --arg s "$FROMMAIL" 'select(.sender==$s) | .queue_id' | postsuper -d -
