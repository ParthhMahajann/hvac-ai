"""Offline provisioning. Each office has a dedicated directory, process and SQLite file."""
import argparse
from getpass import getpass
import os
from pathlib import Path
import re
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('create','account','disable','serve'))
    parser.add_argument('office')
    parser.add_argument('--user', default='owner')
    parser.add_argument('--branch', choices=('CLT','RDU'), default='CLT')
    parser.add_argument('--role', choices=('owner','manager','advisor'))
    parser.add_argument('--port', type=int, default=8101)
    parser.add_argument('--local-model', action='store_true')
    args = parser.parse_args()
    if not re.fullmatch('[a-z][a-z0-9-]{1,31}', args.office):
        parser.error('Use 2–32 lowercase letters, digits or hyphens, starting with a letter')
    if not re.fullmatch('[a-z][a-z0-9_.-]{1,39}', args.user):
        parser.error('Invalid account name')
    root = Path(__file__).resolve().parents[1]
    folder = root / 'data' / ('office-' + args.office)
    target = folder / 'office.db'
    if target.resolve() != target or not target.resolve().is_relative_to(root / 'data'):
        parser.error('Office path must be a dedicated local directory')
    os.environ.update(HVAC_DB=str(target), HVAC_TEST='1', HVAC_CODEX_DEMO='0',
                      HVAC_AI_PROVIDER='ollama' if args.local_model else 'fallback')
    if args.command == 'account' and not args.role:
        parser.error('Choose an explicit role when provisioning or rotating an account')
    if args.command in ('create','account'):
        password = getpass('New fictional office passphrase (14–128 characters): ')
        if not 14 <= len(password) <= 128 or not password.strip() or password != getpass('Repeat passphrase: '):
            parser.error('Check passphrase length and confirmation')
    if args.command == 'create':
        folder.mkdir(exist_ok=False)
        subprocess.run([sys.executable,'-m','app.assurance_demo'], cwd=root, check=True)
    if not target.is_file():
        parser.error('Create a fictional office first')
    from . import office
    from .db import connect, one
    with connect() as c:
        c.execute('BEGIN IMMEDIATE')
        if args.command == 'create':
            office.initialize(c, args.office)
        if not one(c, "SELECT 1 FROM meta WHERE key='office' AND value=?", (args.office,)):
            parser.error('Office identity mismatch')
        if args.command in ('create','account'):
            office.account(c, args.user, args.branch, args.role or "owner", password)
        if args.command == 'disable':
            office.disable(c, args.user)
    if args.command == 'serve':
        os.environ['HVAC_EXPECT_OFFICE'] = args.office
        subprocess.run([sys.executable,'-m','app.launch','--port',str(args.port)], cwd=root, check=True)


if __name__ == '__main__':
    main()
