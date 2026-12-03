import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from jarvis.core.master_folder import MasterFolderManager


class MasterFolderManagerTests(unittest.TestCase):
    def test_existing_unwritable_external_folder_uses_private_fallback(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            external = root / 'external'
            external.mkdir()
            private_home = root / 'private'
            manager = MasterFolderManager()
            manager._get_external_storage_paths = lambda: [str(external)]
            real_named_temporary_file = tempfile.NamedTemporaryFile

            def create_write_probe(*args, **kwargs):
                if Path(kwargs['dir']) == external / 'Jarvis_Master':
                    raise PermissionError('external folder is read-only')
                return real_named_temporary_file(*args, **kwargs)

            with patch('jarvis.core.master_folder.Path.home', return_value=private_home):
                with patch(
                    'jarvis.core.master_folder.tempfile.NamedTemporaryFile',
                    side_effect=create_write_probe,
                ):
                    self.assertTrue(manager.initialize())

            self.assertEqual(manager.master_path, private_home / 'Jarvis_Master')
            self.assertTrue((manager.guides_path).exists())
            self.assertFalse((external / 'Jarvis_Master' / 'guides.json').exists())


if __name__ == '__main__':
    unittest.main()
