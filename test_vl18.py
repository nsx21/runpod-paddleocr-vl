"""GPU 없이 입력 형식과 페이지별 결과를 점검합니다. 실제 OCR 성능은 측정하지 않습니다."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

with patch.dict(sys.modules, {"runpod": MagicMock()}):
    import handler


class Page:
    def save_to_json(self, save_path):
        Path(save_path).write_text('{"ok": true}')

    def save_to_markdown(self, save_path):
        Path(save_path).write_text("example")


class TestHandler(unittest.TestCase):
    def test_outputs(self):
        for kind, count in [("image", 1), ("pdf", 5)]:
            with self.subTest(kind=kind):
                model = MagicMock()
                model.predict_iter.return_value = [Page() for _ in range(count)]
                data = {kind: "data:application/octet-stream;base64,YWJj", "output_format": "both"}
                gpu = MagicMock()
                gpu.device.cuda.memory_allocated.return_value = 0
                with patch.dict(sys.modules, {"paddle": gpu}), patch.object(handler, "pipeline", model):
                    result = handler.handler({"id": "test", "input": data})
                path = Path(model.predict_iter.call_args.args[0])
                self.assertEqual(path.suffix, ".pdf" if kind == "pdf" else ".png")
                self.assertFalse(path.exists())
                self.assertEqual(model.predict_iter.call_args.kwargs["max_new_tokens"], 512)
                self.assertEqual(result["pipeline_version"], "v1.8")
                pages = result["results"][0]["pages"]
                self.assertEqual(len(pages), count)
                for index, page in enumerate(pages):
                    self.assertEqual(page["page"], index)
                    self.assertTrue(page["json"]["ok"])
                    self.assertEqual(page["markdown"], "example")
                    self.assertIsNone(page["source"])

    def test_local_file_rejected(self):
        with self.assertRaises(ValueError):
            handler.prepare_file("pdf", "Dockerfile")


if __name__ == "__main__":
    unittest.main()
