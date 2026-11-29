
import allure
import pytest
from flask import Flask
from openpyxl.styles.builtins import title

from config import Config
from conftest import api_session


from logger import setup_logger
setup_logger()   # 在文件顶部调用一次即可


@allure.feature("文章管理")
class TestPostFlow:


    @pytest.fixture
    def create_post(self,api_session):
        url = f"{Config.BASE_URL}{Config.POSTS_URL}"
        payload = {
            "title": "链路测试文章",
            "content": "这是自动化创建内容"
        }
        response = api_session.post(url, json=payload,timeout=5)
        assert response.status_code == 201,f"前置创建文章失败:{response.text}"

        post_data = response.json()
        yield post_data

        delete_url = f"{Config.BASE_URL}{Config.POSTS_URL}/{post_data['id']}"
        api_session.delete(delete_url, timeout=5)

    @allure.story("创建文章")
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_post(self,api_session):
        url = f"{Config.BASE_URL}{Config.POSTS_URL}"
        payload = {
            "title": "新建文章",
            "content": "正文内容"}
        response = api_session.post(url, json=payload, timeout=5)

        assert response.status_code ==201,f"创建应返回201，实际{response.status_code}"
        data =response.json()
        assert "id" in data,"创建成功必须返回id"
        assert data["title"] == "新建文章","标题应与入参一致"


    def test_create_post_without_title(self,api_session):
        url = f"{Config.BASE_URL}{Config.POSTS_URL}"
        response = api_session.post(url,json={"content":"只有内容没标题"}, timeout=5)

        assert response.status_code == 400,f"缺标题应返400,实际{response.status_code}"
        assert "标题" in response.json().get("error",""),"错误信息应提示标题问题"

    @allure.story("查询文章")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_get_create_post(self,api_session,create_post):

        post_id = create_post["id"]
        url = f"{Config.BASE_URL}{Config.POSTS_URL}/{post_id}"
        response = api_session.get(url, timeout=5)

        assert response.status_code == 200,f"查询应返回 200,实际 {response.status_code}"
        data = response.json()
        assert data["id"] == post_id
        assert data["title"] == create_post["title"], "查询到的标题应与创建时一致"

    @allure.story("创建文章")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_delete_then_get_should_404(self,api_session,create_post):
        post_id = create_post["id"]
        delete_url = f"{Config.BASE_URL}{Config.POSTS_URL}/{post_id}"

        delete_response = api_session.delete(delete_url, timeout=5)
        assert delete_response.status_code == 204,f"删除应返回204，实际{delete_response.status_code}"


        get_response = api_session.get(delete_url, timeout=5)
        assert get_response.status_code == 404,f"删除后查询应返回404，实际{get_response.status_code}"


    @allure.story("查询文章")
    @allure.severity(allure.severity_level.MINOR)
    def test_get_nonexistent_post(self,api_session):

        url = f"{Config.BASE_URL}{Config.POSTS_URL}/999999"
        response = api_session.get(url, timeout=5)

        assert response.status_code ==404,f"不存在的资源应返回404，实际{response.status_code}"

    @allure.story("鉴权校验")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_create_post_without_token(self,public_session):
        url = f"{Config.BASE_URL}{Config.POSTS_URL}"
        response = public_session.post(url, json={"title":"越权创建"}, timeout=5)

        assert response.status_code ==401,f"不带Token应返回401，实际{response.status_code}"



