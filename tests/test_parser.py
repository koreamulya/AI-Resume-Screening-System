import os
import pytest
from app.services.parser import parse_file, clean_text

def test_clean_text():
    raw = "Hello   world!\n\n\nThis is\ta test."
    cleaned = clean_text(raw)
    assert "Hello world!" in cleaned
    assert "\t" not in cleaned

def test_parse_txt_file(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "test_resume.txt"
    p.write_text("Alex Morgan\nEmail: alex@example.com\nSkills: Python, Flask, React", encoding="utf-8")
    
    extracted = parse_file(str(p))
    assert "Alex Morgan" in extracted
    assert "alex@example.com" in extracted
    assert "Python" in extracted
