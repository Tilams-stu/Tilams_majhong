import unittest

from tools.majsoul.paipu import extract_paipu_id, parse_paipu_ref


PAIPU_ID = "250803-7e2cdd58-0850-4922-bec0-f62deb867898_a11902594"


class MajsoulPaipuTest(unittest.TestCase):
    def test_extract_paipu_id_from_majsoul_url(self):
        self.assertEqual(extract_paipu_id(f"https://game.maj-soul.com/1/?paipu={PAIPU_ID}"), PAIPU_ID)

    def test_extract_paipu_id_from_raw_id(self):
        self.assertEqual(extract_paipu_id(PAIPU_ID), PAIPU_ID)

    def test_parse_ref_normalizes_url_and_paths(self):
        ref = parse_paipu_ref(f"copied text {PAIPU_ID}")
        self.assertEqual(ref.url, f"https://game.maj-soul.com/1/?paipu={PAIPU_ID}")
        self.assertTrue(ref.raw_log_path.endswith(f"{PAIPU_ID}.json"))
        self.assertTrue(ref.mjai_log_path.endswith(f"{PAIPU_ID}.json.gz"))


if __name__ == "__main__":
    unittest.main()
