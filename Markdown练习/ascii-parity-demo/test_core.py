# -*- coding: utf-8 -*-
"""
核心逻辑自动化测试（对应《项目需求与设计文档》第五章测试用例 T01~T06）

运行方式：
    python test_core.py

只依赖标准库 unittest，不依赖 tkinter，可在任何 Python 3 环境运行。
"""

import unittest

from ascii_parity_demo import (
    EVEN, ODD,
    char_to_ascii_bits, ascii_bits_to_char, count_ones,
    calc_parity_bit, build_frame, send,
    simulate_channel, choose_error_positions, receive, run_demo,
)


class TestAsciiCodec(unittest.TestCase):
    """ASCII 编解码"""

    def test_char_to_seven_bits(self):
        """字符 -> 7 位二进制，长度必须恒为 7（高位补 0）。"""
        self.assertEqual(char_to_ascii_bits("A"), "1000001")
        self.assertEqual(char_to_ascii_bits(" "), "0100000")   # 空格 32，需要前导 0
        self.assertEqual(len(char_to_ascii_bits("0")), 7)

    def test_round_trip(self):
        """编码后再解码应还原原字符。"""
        for ch in "Hi! 09azAZ":
            self.assertEqual(ascii_bits_to_char(char_to_ascii_bits(ch)), ch)

    def test_non_ascii_rejected(self):
        """T06：中文等非 ASCII 字符应抛 ValueError 而不是崩溃。"""
        with self.assertRaises(ValueError):
            char_to_ascii_bits("中")

    def test_count_ones(self):
        self.assertEqual(count_ones("1000001"), 2)
        self.assertEqual(count_ones("0000000"), 0)


class TestParityBit(unittest.TestCase):
    """校验位计算"""

    def test_T01_even_parity(self):
        """T01：字符 A，偶校验 -> 校验位 0（1 的总数为偶数）。"""
        data = char_to_ascii_bits("A")
        self.assertEqual(data, "1000001")
        self.assertEqual(calc_parity_bit(data, EVEN), "0")

    def test_T02_odd_parity(self):
        """T02：字符 A，奇校验 -> 校验位 1（1 的总数为奇数）。"""
        data = char_to_ascii_bits("A")
        self.assertEqual(calc_parity_bit(data, ODD), "1")

    def test_total_ones_parity_invariant(self):
        """任意可打印字符，整帧 1 的个数奇偶性都应符合所选校验方式。"""
        for code in range(32, 128):
            ch = chr(code)
            frame = build_frame(ch, EVEN)[2]
            odd_count = count_ones(frame) % 2 == 1
            self.assertFalse(odd_count, "偶校验下 %r 的帧中 1 的个数应为偶数" % ch)
            frame = build_frame(ch, ODD)[2]
            self.assertTrue(count_ones(frame) % 2 == 1,
                            "奇校验下 %r 的帧中 1 的个数应为奇数" % ch)

    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            calc_parity_bit("1000001", "mark")


class TestChannelAndReceive(unittest.TestCase):
    """信道干扰与接收检测"""

    def test_T03_single_bit_error_detected(self):
        """T03：翻转首帧第 1 个数据位，单比特错误应被检出。"""
        demo = run_demo("A", EVEN, "first_data")
        self.assertEqual(demo["errors"], [0])
        self.assertFalse(demo["results"][0].ok)

    def test_T04_two_bit_error_missed(self):
        """T04：同一帧内翻转 2 位，奇偶校验漏检（仍判通过），体现检错局限。"""
        demo = run_demo("A", EVEN, "two")
        self.assertEqual(len(demo["flipped"]), 2)
        self.assertEqual(demo["errors"], [])          # 漏检：没有检出任何错误
        self.assertTrue(demo["results"][0].ok)

    def test_T05_no_error_round_trip(self):
        """T05：无干扰发送 Hi，接收端应还原出 Hi。"""
        demo = run_demo("Hi", EVEN, "none")
        self.assertEqual(demo["flipped"], [])
        self.assertEqual(demo["errors"], [])
        self.assertEqual("".join(r.char for r in demo["results"]), "Hi")

    def test_random_error_always_detected(self):
        """随机翻转 1 位属于奇数个错误，必定能被检出。"""
        for _ in range(200):
            demo = run_demo("Hello", ODD, "random")
            self.assertEqual(len(demo["flipped"]), 1)
            self.assertEqual(len(demo["errors"]), 1)

    def test_send_stream_length(self):
        """每个字符一帧，每帧 8 位。"""
        frames = send("Hi", EVEN)
        self.assertEqual(len(frames), 2)
        self.assertTrue(all(len(f.frame) == 8 for f in frames))
        self.assertEqual("".join(f.frame for f in frames), run_demo("Hi", EVEN)["sent_stream"])

    def test_out_of_range_flip_ignored(self):
        """越界的翻转位置应被忽略，不影响比特流。"""
        stream, flipped = simulate_channel("10000010", [99, -1])
        self.assertEqual(stream, "10000010")
        self.assertEqual(flipped, [])

    def test_choose_error_positions_bounds(self):
        """随机/双比特翻转的位置必须落在对应帧范围内。"""
        frames = send("Hello", EVEN)
        for _ in range(100):
            self.assertTrue(choose_error_positions(EVEN, frames, "none") == [])
            pos = choose_error_positions(EVEN, frames, "two")
            self.assertEqual(len(pos), 2)
            self.assertEqual(pos[0] // 8, pos[1] // 8)   # 必须落在同一帧内


if __name__ == "__main__":
    unittest.main(verbosity=2)
