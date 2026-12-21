import os
import re
import sys
import pathlib
from playwright.sync_api import sync_playwright

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

def run_verification():
    html_path = os.path.abspath('index.html')
    file_url = pathlib.Path(html_path).as_uri()
    print(f"Loading: {file_url}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1440, 'height': 900})
        page = context.new_page()
        page.goto(file_url)

        # 1. Verify default Chinese version
        print("\n--- 1. Testing Default (Chinese) ---")
        yield_title_zh = page.locator('[data-i18n="title-test2"]').text_content().strip()
        test_title_zh = page.locator('[data-i18n="title-test1"]').text_content().strip()
        financial_title_zh = page.locator('[data-i18n="title-ai2"]').text_content().strip()
        mcu_title_zh = page.locator('[data-i18n="title-dev6"]').text_content().strip()
        transistor_title_zh = page.locator('[data-i18n="title-dev7"]').text_content().strip()
        soi_title_zh = page.locator('[data-i18n="title-dev8"]').text_content().strip()
        rfpa_title_zh = page.locator('[data-i18n="title-dev9"]').text_content().strip()
        wafer_title_zh = page.locator('[data-i18n="title-test3"]').text_content().strip()
        print(f"Yield Title (ZH): {yield_title_zh}")
        print(f"Test Title (ZH): {test_title_zh}")
        print(f"Financial Title (ZH): {financial_title_zh}")
        print(f"MCU Title (ZH): {mcu_title_zh}")
        print(f"Transistor Title (ZH): {transistor_title_zh}")
        print(f"BCD-SOI Title (ZH): {soi_title_zh}")
        print(f"RF PA Title (ZH): {rfpa_title_zh}")
        print(f"Wafer Process & Sort Title (ZH): {wafer_title_zh}")
        assert "良率" in yield_title_zh, "Failed: Chinese title for Yield not found"
        assert "測試" in test_title_zh, "Failed: Chinese title for Test not found"
        assert "財務" in financial_title_zh, "Failed: Chinese title for Financial not found"
        assert "車用" in mcu_title_zh, "Failed: Chinese title for MCU not found"
        assert "電晶體" in transistor_title_zh, "Failed: Chinese title for Transistor not found"
        assert "BCD-SOI" in soi_title_zh, "Failed: Chinese title for BCD-SOI not found"
        assert "GaN" in rfpa_title_zh, "Failed: Chinese title for RF PA LDMOS vs GaN not found"
        assert "晶圓製程" in wafer_title_zh, "Failed: Chinese title for Wafer Process & Sort not found"

        total_cards_zh = page.locator('article.portal-card').count()
        print(f"Total cards found: {total_cards_zh}")
        assert total_cards_zh == 20, f"Expected 20 cards, got {total_cards_zh}"

        # 2. Click Language Toggle to English
        print("\n--- 2. Toggling Language to English ---")
        page.click("#langToggleBtn")
        page.wait_for_timeout(300)

        # Verify English title in Yield, Financial, MCU, and new Category 03 Dashboards
        yield_title_en = page.locator('[data-i18n="title-test2"]').text_content().strip()
        test_title_en = page.locator('[data-i18n="title-test1"]').text_content().strip()
        financial_title_en = page.locator('[data-i18n="title-ai2"]').text_content().strip()
        mcu_title_en = page.locator('[data-i18n="title-dev6"]').text_content().strip()
        dash1_title_en = page.locator('[data-i18n="title-dash1"]').text_content().strip()
        dash2_title_en = page.locator('[data-i18n="title-dash2"]').text_content().strip()
        dash3_title_en = page.locator('[data-i18n="title-dash3"]').text_content().strip()
        print(f"Yield Title (EN): {yield_title_en}")
        print(f"Test Title (EN): {test_title_en}")
        print(f"Financial Title (EN): {financial_title_en}")
        print(f"MCU Title (EN): {mcu_title_en}")
        print(f"Dash 1 Title (EN): {dash1_title_en}")
        print(f"Dash 2 Title (EN): {dash2_title_en}")
        print(f"Dash 3 Title (EN): {dash3_title_en}")

        chinese_char_pattern = re.compile(r'[\u4e00-\u9fff]')
        assert not chinese_char_pattern.search(yield_title_en), f"Chinese in Yield EN: {yield_title_en}"
        assert not chinese_char_pattern.search(test_title_en), f"Chinese in Test EN: {test_title_en}"
        assert not chinese_char_pattern.search(financial_title_en), f"Chinese in Financial EN: {financial_title_en}"
        assert not chinese_char_pattern.search(mcu_title_en), f"Chinese in MCU EN: {mcu_title_en}"
        assert not chinese_char_pattern.search(dash1_title_en), f"Chinese in Dash 1 EN: {dash1_title_en}"
        assert not chinese_char_pattern.search(dash2_title_en), f"Chinese in Dash 2 EN: {dash2_title_en}"
        assert not chinese_char_pattern.search(dash3_title_en), f"Chinese in Dash 3 EN: {dash3_title_en}"
        assert "Financial & OpEx" in financial_title_en, "Expected 'Financial & OpEx' in title"
        assert "MCU Notes" in mcu_title_en, "Expected 'MCU Notes' in title"
        assert "CSV Parser" in dash1_title_en, "Expected 'CSV Parser' in title"
        assert "SBL Hold Rate" in dash2_title_en, "Expected 'SBL Hold Rate' in title"
        assert "CQC Defect Map" in dash3_title_en, "Expected 'CQC Defect Map' in title"

        # Check all 20 card titles in EN
        titles = page.locator('article h3').all_text_contents()
        print(f"\nAll 20 Card Titles in English:")
        for idx, t in enumerate(titles, 1):
            t_clean = t.strip()
            has_chinese = bool(chinese_char_pattern.search(t_clean))
            print(f"  [{idx:02d}] {t_clean} (Has Chinese: {has_chinese})")
            assert not has_chinese, f"Card {idx} still contains Chinese in EN mode: {t_clean}"

        # Check result count badge in EN
        badge_en = page.locator("#resultCountBadge").text_content().strip()
        print(f"Badge in EN: {badge_en}")
        assert "20 Items" in badge_en, f"Expected '20 Items' in badge, got {badge_en}"

        page.screenshot(path="playwright_en_verification.png", full_page=True)

        # 3. Test Search / Find & Category Filtering
        print("\n--- 3. Testing Search & Category Filters ---")
        page.fill("#searchInput", "MCU")
        page.wait_for_timeout(300)
        visible_cards = page.locator('article:visible').count()
        print(f"Search for 'MCU' -> visible cards: {visible_cards}")
        assert visible_cards == 1, f"Expected 1 card visible for 'MCU', got {visible_cards}"

        page.fill("#searchInput", "")
        page.wait_for_timeout(200)

        # Test Category 02-B Test & Yield Filter
        page.click('[data-filter="cat-test"]')
        page.wait_for_timeout(250)
        test_visible = page.locator('article:visible').count()
        print(f"Filter 'cat-test' -> visible cards: {test_visible}")
        assert test_visible == 3, f"Expected 3 cards visible for 'cat-test', got {test_visible}"

        # Test Category 03 Dashboards Filter
        page.click('[data-filter="cat-dashboards"]')
        page.wait_for_timeout(250)
        dashboards_visible = page.locator('article:visible').count()
        print(f"Filter 'cat-dashboards' -> visible cards: {dashboards_visible}")
        assert dashboards_visible == 3, f"Expected 3 cards visible for 'cat-dashboards', got {dashboards_visible}"

        # Test Category 04 AI Filter
        page.click('[data-filter="cat-ai"]')
        page.wait_for_timeout(250)
        ai_visible = page.locator('article:visible').count()
        print(f"Filter 'cat-ai' -> visible cards: {ai_visible}")
        assert ai_visible == 2, f"Expected 2 cards visible for 'cat-ai', got {ai_visible}"

        # Reset filter to all
        page.click('[data-filter="all"]')
        page.wait_for_timeout(200)
        all_visible = page.locator('article:visible').count()
        print(f"Filter 'all' -> visible cards: {all_visible}")
        assert all_visible == 20, f"Expected 20 cards visible for 'all', got {all_visible}"

        # 4. Test Theme Toggle & Light Mode Contrast
        print("\n--- 4. Testing Theme Toggle & Light Mode Contrast ---")
        page.click("#themeToggleBtn")
        page.wait_for_timeout(250)
        is_light = page.evaluate("document.documentElement.classList.contains('light')")
        print(f"Theme toggled to light: {is_light}")
        assert is_light, "Expected light theme"

        # Verify high contrast colors in light mode
        desc_color = page.locator('article p').first.evaluate('el => window.getComputedStyle(el).color')
        title_color = page.locator('article h3').first.evaluate('el => window.getComputedStyle(el).color')
        print(f"Light Mode Title Color: {title_color} (Expected dark slate #0f172a)")
        print(f"Light Mode Description Color: {desc_color} (Expected high contrast #334155 or #0f172a)")
        assert desc_color in ["rgb(51, 65, 85)", "rgb(15, 23, 42)"], f"Unexpected desc_color: {desc_color}"
        assert title_color == "rgb(15, 23, 42)", f"Expected rgb(15, 23, 42), got {title_color}"

        page.screenshot(path="playwright_light_mode.png", full_page=True)
        print("Saved screenshot: playwright_light_mode.png")

        # Switch back to dark theme
        page.click("#themeToggleBtn")
        page.wait_for_timeout(200)

        # 5. Switch back to Chinese
        print("\n--- 5. Switching back to Chinese ---")
        page.click("#langToggleBtn")
        page.wait_for_timeout(300)
        financial_title_zh_again = page.locator('[data-i18n="title-ai2"]').text_content().strip()
        print(f"Financial Title back in ZH: {financial_title_zh_again}")
        assert "財務" in financial_title_zh_again

        browser.close()
        print("\nALL 20 CARDS, CATEGORY FILTERS, AND LIGHT MODE TESTS PASSED SUCCESSFULLY! ✅")

if __name__ == '__main__':
    run_verification()
