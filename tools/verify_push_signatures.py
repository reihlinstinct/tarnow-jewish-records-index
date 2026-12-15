"""Local proposal only. Run with independently trusted fingerprints and keyring."""
import os
import subprocess

AUTOMATION = 'D9AD033086DA866791E1616FFFEAA024C5F45CBA'
WEB_FLOW = '968479A1AFF927E37D1A566BB5690EEEBB952194'


def git(*args, cwd=None, env=None, required=True):
    return subprocess.run(['git', *args], cwd=cwd, env=env, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          check=required)


def signer(sha, keyring):
    env = {**os.environ, 'GNUPGHOME': keyring}
    result = git('-c', 'gpg.program=/usr/bin/gpg', 'verify-commit', '--raw', sha,
                 env=env, required=False)
    if result.returncode or any(line.startswith(('[GNUPG:] REVKEYSIG ',
                                                '[GNUPG:] EXPKEYSIG ',
                                                '[GNUPG:] EXPSIG '))
                                for line in result.stderr.splitlines()):
        return None
    matches = [line.split()[2] for line in result.stderr.splitlines()
               if line.startswith('[GNUPG:] VALIDSIG ')]
    return matches[0] if len(matches) == 1 else None


def clean_merge_tree(left, right):
    # No checkout of candidate worktree, no external merge drivers. Linux Git
    # in hosted CI must support merge-tree --write-tree (Git 2.38+).
    result = git('merge-tree', '--write-tree', left, right, required=False)
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def verify(before, after, keyring, automation=AUTOMATION, web_flow=WEB_FLOW,
           tree_for_merge=clean_merge_tree):
    # Fail shut on missing, zero, shallow or non-forward boundaries.
    if git('rev-parse', '--is-shallow-repository').stdout.strip() != 'false':
        raise ValueError('full history is required')
    if git('merge-base', '--is-ancestor', before, after, required=False).returncode:
        raise ValueError('not a forward update from a known previous head')
    frontier = git('rev-list', '--first-parent', f'{before}..{after}').stdout.split()
    if not frontier or git('rev-parse', '--verify', f'{frontier[-1]}^1', required=False).stdout.strip() != before:
        raise ValueError('previous head is not on the first-parent path')
    for sha in git('rev-list', f'{before}..{after}').stdout.split():
        signed_by = signer(sha, keyring)
        if signed_by == automation:
            continue
        parents = git('show', '-s', '--format=%P', sha).stdout.split()
        if signed_by == web_flow and sha in frontier and len(parents) == 2:
            tree = git('rev-parse', f'{sha}^{{tree}}').stdout.strip()
            if tree_for_merge(*parents) == tree:
                continue
        raise ValueError(f'commit rejected: {sha}')


def main():
    from pathlib import Path
    import re
    import sys
    import tempfile

    event, before, after = sys.argv[1:]
    if event not in ('pull_request', 'push') or not all(
            re.fullmatch('[0-9a-f]{40}', x) and x != '0'*40 for x in (before, after)):
        raise ValueError('unexpected event or commit boundary')
    git('cat-file', '-e', f'{before}^{{commit}}')
    git('cat-file', '-e', f'{after}^{{commit}}')
    if git('rev-parse', '--is-shallow-repository').stdout.strip() != 'false':
        raise ValueError('full history is required')
    with tempfile.TemporaryDirectory() as keys:
        subprocess.run(['/usr/bin/gpg', '--batch', '--no-options', '--homedir', keys, '--import',
                        '.github/signing-key.asc', '.github/github-web-flow.asc'], check=True)
        if event == 'push':
            verify(before, after, keys)
        else:
            for sha in git('rev-list', f'{before}..{after}').stdout.split():
                if signer(sha, keys) != AUTOMATION:
                    raise ValueError(f'non-pinned signature on PR commit: {sha}')
    print('Signature verification passed')


if __name__ == '__main__':
    main()
