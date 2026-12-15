import os
import re
import subprocess
import tempfile
import unittest

from tools.verify_push_signatures import clean_merge_tree, git, verify


class SignedGraph(unittest.TestCase):
    def test_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            saved = os.getcwd()
            try:
                os.chdir(tmp)
                git('init', '-q')
                git('config', 'user.name', 'Fixture')
                git('config', 'user.email', 'fixture@example.test')
                os.mkdir('keys', 0o700)
                keys = os.path.abspath('keys')
                env = {**os.environ, 'GNUPGHOME': keys}
                ids = []
                for name in ['content', 'web', 'foreign']:
                    subprocess.run(['gpg','--batch','--passphrase','','--quick-generate-key',
                                    f'{name} <{name}@example.test>', 'ed25519','sign','1d'],
                                   env=env, check=True, capture_output=True)
                    listed = subprocess.check_output(['gpg','--with-colons','--fingerprint',
                                                      f'{name}@example.test'], env=env, text=True)
                    ids.append(next(row.split(':')[9] for row in listed.splitlines()
                                    if row.startswith('fpr:')))
                automation, web, foreign = ids
                git('commit', '--allow-empty', '-qm', 'base')
                base = git('rev-parse', 'HEAD').stdout.strip()
                tree = git('rev-parse', 'HEAD^{tree}').stdout.strip()
                with open('extra', 'w') as f:
                    f.write('unexpected content\n')
                git('add','extra')
                changed = git('write-tree').stdout.strip()

                def commit(key, *parents, obj=tree):
                    flags = [f'-S{key}'] if key else []
                    return git('commit-tree', obj, '-m', 'fixture', *flags,
                               *(part for p in parents for part in ('-p',p)), env=env).stdout.strip()

                def run(tip, accepted):
                    if accepted:
                        verify(base, tip, keys, automation, web, lambda *p: tree)
                    else:
                        with self.assertRaises(ValueError):
                            verify(base, tip, keys, automation, web, lambda *p: tree)

                trusted = commit(automation, base)
                for name, tip, accepted in [
                    ('pinned content',trusted,True),
                    ('web envelope + pinned topic',commit(web,base,trusted),True),
                    ('unsigned content',commit(None,base),False),
                    ('different key',commit(foreign,base),False),
                    ('web-signed content',commit(web,base),False),
                    ('web envelope wraps unsigned content',commit(web,base,commit(None,base)),False),
                    ('web envelope wraps foreign content',commit(web,base,commit(foreign,base)),False),
                    ('web envelope edits tree',commit(web,base,trusted,obj=changed),False),
                    ('web envelope with three parents',commit(web,base,trusted,commit(foreign,base)),False),
                    ('two verified first-parent steps',commit(web,trusted,base),True),
                ]:
                    with self.subTest(name=name):
                        run(tip,accepted)
                branch = commit(automation)
                with self.subTest(name='not a forward first-parent update'):
                    run(commit(web,branch,base),False)
            finally:
                os.chdir(saved)


class RealGitReplay(unittest.TestCase):
    def test_clean_and_conflicting_replay(self):
        version = git('--version').stdout
        major, minor = (int(x) for x in re.search(r'(\d+)\.(\d+)', version).groups())
        if (major, minor) < (2, 38):
            if os.environ.get('GITHUB_ACTIONS') == 'true':
                self.fail('hosted Git does not support merge-tree --write-tree')
            self.skipTest('requires Git 2.38 or newer')
        with tempfile.TemporaryDirectory() as root:
            old = os.getcwd()
            try:
                os.chdir(root)
                git('init', '-q')
                git('config', 'user.name', 'Test')
                git('config', 'user.email', 'merge@example.test')
                def make(path, text):
                    with open(path,'w') as f:
                        f.write(text+'\n')
                    git('add', path)
                    git('commit', '-qm', text)
                    return git('rev-parse','HEAD').stdout.strip()
                base = make('shared','base')
                left = make('shared','left')
                git('checkout','--detach',base)
                right = make('independent','right')
                replay = clean_merge_tree(left,right)
                self.assertIsNotNone(replay)
                self.assertIn('independent',git('ls-tree','--name-only',replay).stdout)
                git('checkout','--detach',base)
                conflict = make('shared','conflict')
                self.assertIsNone(clean_merge_tree(left,conflict))
            finally:
                os.chdir(old)


if __name__ == '__main__':
    unittest.main()
