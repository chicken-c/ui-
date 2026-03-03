import pytest
from playwright.sync_api import Page, expect

from page.login_page import LoginPage


class TestLogin:
    """登录功能"""

    @pytest.fixture(scope="function",autouse=True)
    def start_for_each(self,page:Page):
        print("for rach--start: 打开新页面访问登录页")
        self.login = LoginPage(page)
        self.login.navigate()
        yield
        print("for each--end: 后置操作")


    def test_login_1(self):
        """用户名为空,点登录"""
        self.login.fill_username("")
        self.login.fill_password("123456")
        self.login.click_login_btn()

        expect(self.login.locator_username_tip1).to_be_visible()
        expect(self.login.locator_username_tip1).to_contain_text("不能为空")

    def test_login_2(self):
        """用户名大于30字符"""
        self.login.fill_username("11111111111111111111111111111111111111111111")

        expect(self.login.locator_username_tip2).to_be_visible()
        expect(self.login.locator_username_tip2).to_contain_text("30位字符")
        expect(self.login.locator_login_btn).not_to_be_enabled()

    def test_login_3(self):
        """用户名有特殊字符"""
        self.login.fill_username("@@")

        expect(self.login.locator_username_tip3).to_be_visible()
        expect(self.login.locator_username_tip3).to_contain_text("特殊字符")
        expect(self.login.locator_login_btn).not_to_be_enabled()

    def test_login_4(self):
        """密码为空,点登录"""
        self.login.fill_username("test")
        self.login.fill_password("")
        self.login.click_login_btn()

        expect(self.login.locator_password_tip1).to_be_visible()
        expect(self.login.locator_password_tip1).to_contain_text("不能为空")

    def test_login_5(self):
        """密码大于16字符"""
        self.login.fill_password("11111111111111111111111111111111111111111111")

        expect(self.login.locator_password_tip2).to_be_visible()
        expect(self.login.locator_password_tip2).to_contain_text("16位字符")
        expect(self.login.locator_login_btn).not_to_be_enabled()

    def test_login_6(self):
        """密码有特殊字符"""
        self.login.fill_password("@@")

        expect(self.login.locator_password_tip3).to_be_visible()
        expect(self.login.locator_password_tip3).to_contain_text("特殊字符")
        expect(self.login.locator_login_btn).not_to_be_enabled()

    def test_login_register_link(self):
        """没有账号？ 点击注册 链接测试"""
        expect(self.login.locator_register_link).to_have_attribute("href","register.html")
        self.login.click_register_link()

        expect(self.login.page).to_have_title("注册")
        expect(self.login.page).to_have_url("register.html")

    @pytest.mark.parametrize(["username", "password"],[
        ("test", "12345678"),
        ("test1", "12345678"),
        ("test2", "12345678")
    ])
    def test_login_error(self,username,password):
        """登录失败场景"""
        self.login.fill_username(username)
        self.login.fill_password(password)
        self.login.click_login_btn()

        expect(self.login.locator_login_error).to_be_visible()
        expect(self.login.locator_login_error).to_contain_text("账号或密码不正确")

    def test_login_success_1(self):
        """登录正常流程，登录成功 断言新页面标题和url"""
        self.login.fill_username("test")
        self.login.fill_password("123456")
        self.login.click_login_btn()

        expect(self.login.page).to_have_title("首页")
        expect(self.login.page).to_have_url("/index.html")

    def test_login_success_2(self):
        """登录正常流程，登录成功 断言expect_navigation"""
        self.login.fill_username("test")
        self.login.fill_password("123456")

        with self.login.page.expect_navigation(url="**/index.html"):
            self.login.click_login_btn()

        expect(self.login.page).to_have_title("首页")
        expect(self.login.page).to_have_url("/index.html")


    def test_login_success_ajax_request(self):
        """登录正常流程，获取异步ajax请求"""
        self.login.fill_username("test")
        self.login.fill_password("123456")

        with self.login.page.expect_request("**/api/login") as req:
            self.login.click_login_btn()

        print(req.value)
        assert req.value.method == "POST"
        assert req.value.headers["content-type"] == "application/json"
        assert req.value.post_data_json == {
            "username": "test",
            "password": "123456"
        }


    def test_login_success_ajax_response(self):
        """登录正常流程，获取异步ajax响应"""
        self.login.fill_username("test")
        self.login.fill_password("123456")

        with self.login.page.expect_response("**/api/login") as resp:
            self.login.click_login_btn()

        print(resp)
        assert resp.value.ok
        assert resp.value.status == 200