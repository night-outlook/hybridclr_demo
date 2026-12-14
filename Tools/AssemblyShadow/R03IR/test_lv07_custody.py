"""Synthetic sealed-control fixtures; no Mac or retained project access."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from hashlib import sha256

import lv07_custody as c


class Custody(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()/'control'
        self.root.mkdir()
        evidence=dict(binding=dict(trial='/synthetic/trial',digest='a'*64,repositories={'demo':'b'*40}))
        binding=c.fingerprint(evidence)
        staged=self.put('candidate-release/source.h',b'header')
        obj=self.put('Library/Bee/action.o',b'object')
        app=self.put('R03Isolated.app/Contents/image',b'app')
        log=self.put('compile.log',b'command record')
        files={'Contents/image':self.hash(app)}
        modes={'Contents/image':app.stat().st_mode}
        actions={'0':dict(kind='compile',records={'compile.log':self.hash(log)},
                          outputs={str(obj):self.identity(obj)})}
        stage=self.put('native-rebuild.json',dict(bindingSha256=binding,evidence=evidence,
                       files=[dict(path='source.h',size=staged.stat().st_size,sha256=self.hash(staged))]))
        self.put('native-inputs.json',{str(staged):self.identity(staged),
                 '/synthetic/external.h':dict(resolved='/synthetic/external.h',device=1,inode=2,sha256='c'*64)})
        package=c.fingerprint(dict(files=files,modes=modes))
        idx=self.put('action-index.json',dict(role='candidate-variants',trialSha256='a'*64,
            repositories=evidence['binding']['repositories'],buildAccepted=False,runtimeAcceptance=False,
            counts={'compile':1},actions=actions,packageSha256=package))
        records={p.name:self.hash(p) for p in self.root.iterdir() if p.is_file()}
        receipt=self.put('supervised.json',dict(role='candidate-variants',trial='/synthetic/trial',
            trialSha256='a'*64,buildAccepted=False,runtimeAcceptance=False,files=files,modes=modes,records=records))
        self.inspection=dict(control=str(self.root),bindingSha256=binding,evidence=evidence,files=1,
                             inventorySha256=c.fingerprint({'source.h':self.hash(staged)}))
        self.prior=dict(control=self.root.name,binding=binding,supervised=self.hash(receipt),index=self.hash(idx),
                        counts={'compile':1},package={'packageSha256':package})
        self.build=dict(self.prior,stageSha256=self.hash(stage))
        self.counts=dict(records=len(records),actions=1,appFiles=1,outputs=1,stageFiles=1)

    def put(self,name,value):
        p=self.root/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(value if isinstance(value,bytes) else json.dumps(value,sort_keys=True).encode())
        return p

    def hash(self,p):
        return sha256(p.read_bytes()).hexdigest()

    def identity(self,p):
        st=p.stat()
        return dict(resolved=str(p),sha256=self.hash(p),device=st.st_dev,inode=st.st_ino)

    def audit(self):
        return c.audit(self.root,self.inspection,self.build,self.prior,counts=self.counts)

    def test_exact_roster_and_no_authority(self):
        r=self.audit()
        self.assertEqual(r['result'],'SealedRosterMatched')
        self.assertEqual(r['counts']['uniqueSealedFiles'],8)
        self.assertEqual(r['counts']['externalCompilerInputsNotRead'],1)
        self.assertFalse(r['executionAuthorized'])
        self.assertFalse(r['historicalUnsealedCustodyProven'])
        self.assertFalse(r['wholePoolAdmissionProven'])
        self.assertEqual(r['cleanupCreditBytes'],0)
        self.assertEqual(r,self.audit())

    def test_unbound_file_is_not_a_pass(self):
        self.put('unsealed/extra',b'unbound')
        r=self.audit()
        self.assertEqual(r['result'],'UnboundFilesPresent')
        self.assertEqual(r['unboundNames'],['unsealed/extra'])
        self.assertFalse(r['executionAuthorized'])

    def test_staged_content_changed(self):
        self.put('candidate-release/source.h',b'changed')
        with self.assertRaisesRegex(ValueError,'Sealed file differs'):
            self.audit()

    def test_output_inode_changed_same_bytes(self):
        p=self.root/'Library/Bee/action.o'
        p.rename(self.root/'old-object')
        self.put('Library/Bee/action.o',b'object')
        with self.assertRaisesRegex(ValueError,'Sealed file differs'):
            self.audit()

    def test_top_level_seal_changed(self):
        self.put('action-index.json',b'{}')
        with self.assertRaisesRegex(ValueError,'Seal changed'):
            self.audit()

    def test_missing_file(self):
        (self.root/'compile.log').unlink()
        with self.assertRaises(FileNotFoundError):
            self.audit()

    def test_symlink_refused(self):
        p=self.root/'candidate-release/source.h'
        p.rename(self.root/'actual-header')
        p.symlink_to(self.root/'actual-header')
        with self.assertRaisesRegex(ValueError,'Noncanonical regular file'):
            self.audit()

    def test_staged_hardlink_refused(self):
        (self.root/'other-header').hardlink_to(self.root/'candidate-release/source.h')
        with self.assertRaisesRegex(ValueError,'Sealed file differs'):
            self.audit()

    def test_app_mode_changed(self):
        (self.root/'R03Isolated.app/Contents/image').chmod(0o700)
        with self.assertRaisesRegex(ValueError,'Sealed file differs'):
            self.audit()

    def test_wrong_binding(self):
        self.prior['binding']='0'*64
        with self.assertRaisesRegex(ValueError,'Wrong published control binding'):
            self.audit()

    def test_noncanonical_paths(self):
        for path in ('','/file','a/../b','./a','a//b','a/'):
            with self.subTest(path=path),self.assertRaises(ValueError):
                c.relative(path)
        with self.assertRaises(ValueError):
            c.absolute_name(self.root,str(self.root.parent/'foreign'))
        with self.assertRaises(ValueError):
            c.absolute_name(self.root,str(self.root)+'/../foreign')

    def test_duplicate_keys(self):
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            c.loads(b'{"key":1,"key":2}')


if __name__=='__main__':
    unittest.main()
