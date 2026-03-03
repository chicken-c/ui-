import json
import uuid

import pytest
from playwright.sync_api import expect
from mocks.mock_api import mock_project_400, mock_project_500
from page.add_project_page import AddProjectPage

class TestAddProject:
    """添加项目功能"""

    @pytest.fixture(scope="function",autouse=True)
    def start_for_each(self,page):
        print("start_for_each: 打开项目页")
        self.add_project = AddProjectPage(page)
        self.add_project.navigate()
        yield
        print("start_for_each: 后置操作")

    @pytest.mark.parametrize(["name","app","desc"],[
        ("!@","12345",""),
        ("1111111111111111111111111111111111111111111111","12345",""),
        ("123","!@",""),
        ("123","222222222222222222222222222222222222222222222222222222","")
    ])
    def test_add_project_disabled(self,name,app,desc):
        """添加项目失败 名称-app-desc不符合要求"""
        self.add_project.fill_project_name(name)
        self.add_project.fill_project_app(app)
        self.add_project.fill_project_desc(desc)

        expect(self.add_project.locator_save_btn).not_to_be_enabled()

    def test_add_project_null(self):
        """添加项目失败 项目名为空"""
        self.add_project.fill_project_name("")
        self.add_project.fill_project_app("123")
        self.add_project.fill_project_desc("123")
        # 点击按钮后，按钮不可用，项目名不为空错误提示显示出来
        self.add_project.click_save_btn()

        expect(self.add_project.locator_save_btn).not_to_be_enabled()

    def test_add_project_success(self):
        """添加项目成功"""
        self.add_project.fill_project_name(
            str(uuid.uuid4()).replace("-", "")[:25]
        )
        self.add_project.fill_project_app("xx")
        self.add_project.fill_project_desc("xxXX")

        with self.add_project.page.expect_navigation(url="**/list_project.html"):
            self.add_project.click_save_btn()

        expect(self.add_project.page).to_have_title("项目列表")
        expect(self.add_project.page).to_have_url("/list_project.html")

    def test_add_project_success2(self):
        """添加项目成功 断言项目列表新增加的项目"""
        new_project_name = str(uuid.uuid4()).replace("-", "")[:25]
        self.add_project.fill_project_name(new_project_name)
        self.add_project.fill_project_app("xx")
        self.add_project.fill_project_desc("xxXX")
        self.add_project.click_save_btn()

        # 等待新页面加载完成
        self.add_project.page.wait_for_load_state('networkidle')
        print(f"新增项目名称: {new_project_name}")
        # 获取项目名称这一列所有locator
        locator_projects = self.add_project.page.locator("//*[@id='table']/tbody/tr/td[3]/a")
        project_names = [i.inner_text() for i in locator_projects.all()]
        print(f"获取页面 table 表格-项目名称列全部内容: {project_names}")
        assert new_project_name in project_names

    def test_add_project_400(self):
        """项目添加失败 项目名已存在 mock400"""
        self.add_project.fill_project_name("123")
        self.add_project.fill_project_app("123")
        self.add_project.fill_project_desc("123")


        self.add_project.page.route(**mock_project_400)
        self.add_project.click_save_btn()

        expect(self.add_project.page.locator(".bootbox-body")).to_contain_text("已存在")

    def test_add_project_500(self):
        """项目添加失败 服务器异常 mock500"""
        self.add_project.fill_project_name("123")
        self.add_project.fill_project_app("123")
        self.add_project.fill_project_desc("123")


        self.add_project.page.route(**mock_project_500)
        self.add_project.click_save_btn()

        expect(self.add_project.page.locator(".bootbox-body")).to_contain_text("操作异常")


    @pytest.mark.xfail
    def test_error(self):
        self.add_project.fill_project_desc("123123123")
        assert 1 == 2