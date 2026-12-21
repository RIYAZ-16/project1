
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "app" / "index.html").read_text(encoding="utf-8")
CSS = (ROOT / "app" / "style.css").read_text(encoding="utf-8")
 
 
def test_page_title_and_heading_exist():
    assert "<title>Zetlan | DevOps Delivery Platform</title>" in HTML
    assert "Ship with confidence." in HTML
    assert "Operate with clarity." in HTML
 
 
def test_delivery_stack_is_documented():
    for technology in ("GitHub", "Jenkins", "Docker", "Kubernetes"):
        assert technology in HTML
 
 
def test_pipeline_stages_are_present():
    for stage in ("Code commit", "Continuous integration", "Image packaging", "Continuous deployment"):
        assert stage in HTML
 
 
def test_two_server_architecture_is_present():
    assert "Jenkins EC2" in HTML
    assert "Kubernetes EC2" in HTML
    assert "PRIVATE VPC NETWORK" in HTML
 
 
def test_health_check_button_and_message_are_present():
    assert 'id="healthButton"' in HTML
    assert "application is responding" in HTML
 
 
def test_responsive_and_accessible_features_exist():
    assert "@media (max-width: 760px)" in CSS
    assert "@media (max-width: 480px)" in CSS
    assert 'aria-live="polite"' in HTML
    assert ".skip-link" in CSS