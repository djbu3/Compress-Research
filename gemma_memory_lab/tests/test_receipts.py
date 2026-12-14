import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest

from tools.checkpoint_pair import compare, inspect


def write_weights(path, tensor):
    header = json.dumps({tensor: {"dtype": "U8", "shape": [2], "data_offsets": [0, 2]}}).encode()
    path.write_bytes(struct.pack("<Q", len(header)) + header + b"ab")


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name) / "PRIVATE"
        self.dpo = Path(temp.name) / "epoch1/checkpoint/model"
        for root, n in ((self.base, 1), (self.dpo, 4)):
            root.mkdir(parents=True)
            for name in ("tokenizer_config.json", "tokenizer.json"):
                (root / name).write_text("{}")
            (root / "chat_template.jinja").write_text("SECRET_TEMPLATE")
            (root / "config.json").write_text(json.dumps({"text_config": {
                "model_type": "gemma4_text", "hidden_size": 1, "num_hidden_layers": 2,
                "num_attention_heads": 3, "num_key_value_heads": 4, "vocab_size": 5}}))
            mapping = {str(i): f"model-{i}.safetensors" for i in range(n)}
            for tensor, filename in mapping.items():
                write_weights(root / filename, tensor)
            (root / "model.safetensors.index.json").write_text(json.dumps({"weight_map": mapping}))
        write_weights(self.dpo / "kvshared_from_base.safetensors", "kv")
        epoch = self.dpo.parent.parent
        (epoch / "adapter").mkdir()
        for marker in ("DPO_COMPLETE.json", "MERGE_COMPLETE.json"):
            (epoch / marker).write_text("{}")
        (epoch / "adapter/adapter_config.json").write_text(json.dumps({
            "base_model_name_or_path": str(self.base)}))
        write_weights(epoch / "adapter/adapter_model.safetensors", "lora")

    def test_receipt_is_private_and_detects_changes(self):
        pair = compare(self.dpo, self.base)
        self.assertTrue(pair["adapter_base_path_matches"])
        self.assertFalse(pair["same_tensor_shapes"])
        self.assertEqual(pair["status"], "artifact_inventory_only")
        self.assertNotIn("PRIVATE", json.dumps(pair))
        self.assertNotIn("SECRET_TEMPLATE", json.dumps(pair))
        (self.dpo / "chat_template.jinja").write_text("different")
        other = compare(self.dpo, self.base)
        self.assertNotEqual(pair["round1"]["revision"], other["round1"]["revision"])
        self.assertFalse(other["same_template"])

    def test_bad_index_and_incomplete_tensor_are_rejected(self):
        (self.base / "model.safetensors.index.json").write_text('{"weight_map":{}}')
        with self.assertRaisesRegex(ValueError, "Shard map"):
            inspect(self.base)
        path = self.dpo / "model-0.safetensors"
        path.write_bytes(path.read_bytes()[:-1])
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            inspect(self.dpo, True)
