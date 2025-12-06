from __future__ import annotations
from .base import BaseUISubWnd
from wxauto.ui.component import (
    CMenuWnd
)
from wxauto.param import (
    WxParam, 
    WxResponse,
)
from wxauto.languages import *
from wxauto.utils import (
    SetClipboardText,
    SetClipboardFiles,
    uilock
)
from wxauto.logger import wxlog
from wxauto.uia import RollIntoView, Control
from typing import (
    List,
    Union
)
import time
import re

class SessionBox:
    def __init__(self, control, parent):
        self.control: Control = control
        self.root = parent.root
        self.parent = parent
        self.top_control = control.GetTopLevelControl()
        self.init()

    def _lang(self, text: str) -> str:
        return WECHAT_SESSION_BOX.get(text, {WxParam.LANGUAGE: text}).get(WxParam.LANGUAGE)

    def init(self):
        """初始化SessionBox控件 - 适配微信4.x mmui框架
        
        搜索框位置：mmui::ChatMasterView → mmui::XSearchField → mmui::XValidatorTextEdit
        """
        wxlog.debug(f"[DEBUG] SessionBox.init() - self.control: {self.control.ClassName}, Name: {self.control.Name}")
        
        # 1. 搜索框定位（在ChatMasterView中，通过XSearchField容器定位）
        # 先找到ChatMasterView
        chat_master_view = self.top_control.GroupControl(
            ClassName='mmui::ChatMasterView',
            searchDepth=15
        )
        wxlog.debug(f"[DEBUG] chat_master_view exists: {chat_master_view.Exists(0) if chat_master_view else False}")
        
        if chat_master_view.Exists(0):
            # 从ChatMasterView中找XSearchField
            search_field = chat_master_view.GroupControl(
                ClassName='mmui::XSearchField',
                searchDepth=5
            )
            if search_field.Exists(0):
                # 从XSearchField中找搜索框
                self.searchbox = search_field.EditControl(
                    ClassName='mmui::XValidatorTextEdit',
                    searchDepth=2
                )
                if not self.searchbox.Exists(0):
                    # 降级：使用Name
                    self.searchbox = search_field.EditControl(
                        Name=self._lang('搜索'),
                        searchDepth=2
                    )
            else:
                # 降级：直接从ChatMasterView找EditControl
                self.searchbox = chat_master_view.EditControl(
                    ClassName='mmui::XValidatorTextEdit',
                    searchDepth=10
                )
        else:
            # 最后降级：从control找（原3.x方式）
            self.searchbox = self.control.EditControl(
                Name=self._lang('搜索'),
                searchDepth=10
            )
        
        # 2. 会话列表定位（从ChatMasterView中查找）
        # 根据控件树：ChatMasterView → ChatSessionList → XTableView
        if chat_master_view.Exists(0):
            # 从ChatMasterView查找会话列表
            self.session_list = chat_master_view.ListControl(
                AutomationId='session_list',
                searchDepth=10
            )
            if not self.session_list.Exists(0):
                # 降级策略第2级：ClassName
                self.session_list = chat_master_view.ListControl(
                    ClassName='mmui::XTableView',
                    searchDepth=10
                )
            if not self.session_list.Exists(0):
                # 降级策略第3级：Name
                self.session_list = chat_master_view.ListControl(
                    Name=self._lang('会话'), 
                    searchDepth=10
                )
            wxlog.debug(f"[DEBUG] session_list found from ChatMasterView: {self.session_list.Exists(0)}")
        else:
            # 降级：从self.control查找（兼容旧版本）
            self.session_list = self.control.ListControl(
                AutomationId='session_list',
                searchDepth=10
            )
            wxlog.debug(f"[DEBUG] session_list found from self.control: {self.session_list.Exists(0)}")
        
        # 3. 折叠的群聊列表
        self.archived_session_list = self.control.ListControl(
            Name=self._lang('折叠的群聊'), 
            searchDepth=7
        )

    def get_session(self) -> List[SessionElement]:
        wxlog.debug(f"[DEBUG] session_list exists: {self.session_list.Exists(0)}")
        if self.session_list.Exists(0):
            children = self.session_list.GetChildren()
            wxlog.debug(f"[DEBUG] session_list有{len(children)}个子项")
            return [
                SessionElement(i, self) 
                for i in children
                if i.Name != self._lang('折叠置顶聊天')
                and not re.match(self._lang('re_置顶聊天'), i.Name)
                and i.BoundingRectangle.height() != 0
            ]
        elif self.archived_session_list.Exists(0):
            wxlog.debug("[DEBUG] 使用archived_session_list")
            return [SessionElement(i, self) for i in self.archived_session_list.GetChildren()]
        else:
            wxlog.debug("[DEBUG] session_list和archived_session_list都不存在")
            return []
    
    def roll_up(self, n: int=5):
        self.control.MiddleClick()
        self.control.WheelUp(wheelTimes=n)

    def roll_down(self, n: int=5):
        self.control.MiddleClick()
        self.control.WheelDown(wheelTimes=n)

    def search(
            self, 
            keywords: str,
            force: bool = False,
            force_wait: Union[float, int] = 0.5
        ):
        """搜索联系人 - 微信4.x版本
        
        搜索框位置：mmui::ChatMasterView → mmui::XSearchField → mmui::XValidatorTextEdit
        """
        # 右键搜索框，粘贴关键词
        self.searchbox.RightClick()
        SetClipboardText(keywords)
        menu = CMenuWnd(self)
        menu.select('粘贴')

        # 等待搜索结果
        search_result = self.control.ListControl(RegexName='.*?IDS_FAV_SEARCH_RESULT.*?')

        if force:
            time.sleep(force_wait)

        return [SearchResultElement(i) for i in search_result.GetChildren()]
    
    def switch_chat(
            self, 
            keywords: str, 
            exact: bool = False,
            force: bool = False,
            force_wait: Union[float, int] = 0.5,
            double_click: bool = False
        ):
        wxlog.debug(f"切换聊天窗口: {keywords}, exact={exact}, double_click={double_click}")

        sessions = self.get_session()
        wxlog.debug(f"[DEBUG] 获取到{len(sessions)}个会话")
        for i, session in enumerate(sessions):
            wxlog.debug(f"[DEBUG]   [{i}] {session.name}")
            if (
                keywords == session.name 
                and session.control.BoundingRectangle.height()
            ):
                wxlog.debug(f"[DEBUG] 在会话列表中找到: {keywords}")
                session.switch(double_click=double_click)
                # 等待聊天窗口切换完成
                time.sleep(0.5 if not double_click else 1.0)
                wxlog.debug(f"[DEBUG] 已{'双击' if double_click else '点击'}会话，等待{1.0 if double_click else 0.5}秒")
                return keywords
        
        wxlog.debug(f"[DEBUG] 会话列表中未找到'{keywords}'，需要搜索")
        
        search_box = self.control.ListControl(RegexName='.*?IDS_FAV_SEARCH_RESULT.*?')
        search_result = self.search(keywords, force, force_wait)

        t0 = time.time()
        while time.time() -t0 < WxParam.SEARCH_CHAT_TIMEOUT:
            results = []
            search_result_items = search_box.GetChildren()
            highlight_who = re.sub(r'(\s+)', r'</em>\1<em>', keywords)
            for search_result_item in search_result_items:
                item_name = search_result_item.Name
                if (
                    search_result_item.ControlTypeName == 'PaneControl'
                    and search_result_item.TextControl(Name='聊天记录').Exists(0)
                ) or item_name == f'搜索 {keywords}':
                    break
                elif (
                    search_result_item.ControlTypeName == 'ListItemControl'
                    and search_result_item.TextControl(Name=f"微信号: <em>{keywords}</em>").Exists(0)
                ):
                    wxlog.debug(f"{keywords} 匹配到微信号：{item_name}")
                    search_result_item.Click()
                    return item_name
                elif (
                    search_result_item.ControlTypeName == 'ListItemControl'
                    and search_result_item.TextControl(Name=f"昵称: <em>{highlight_who}</em>").Exists(0)
                ):
                    wxlog.debug(f"{keywords} 匹配到昵称：{item_name}")
                    search_result_item.Click()
                    return item_name
                elif (
                    search_result_item.ControlTypeName == 'ListItemControl'
                    and search_result_item.TextControl(Name=f"群聊名称: <em>{highlight_who}</em>").Exists(0)
                ):
                    wxlog.debug(f"{keywords} 匹配到群聊名称：{item_name}")
                    search_result_item.Click()
                    return item_name
                elif (
                    search_result_item.ControlTypeName == 'ListItemControl'
                    and keywords == item_name
                ):
                    wxlog.debug(f"{keywords} 完整匹配")
                    search_result_item.Click()
                    return keywords
                elif (
                    search_result_item.ControlTypeName == 'ListItemControl'
                    and keywords in item_name
                ):
                    results.append(search_result_item)
            
        if exact:
            wxlog.debug(f"{keywords} 未精准匹配，返回None")
            if search_box.Exists(0):
                search_box.SendKeys('{Esc}')
            return None
        if results:
            wxlog.debug(f"{keywords} 匹配到多个结果，返回第一个")
            results[0].Click()
            return results[0].Name
        
        if search_box.Exists(0):
            search_box.SendKeys('{Esc}')

    # @uilock
    def open_separate_window(self, name: str):
        """打开独立窗口
        
        Args:
            name: 联系人/群名称
            
        Returns:
            WxResponse: 成功返回包含nickname的success响应，失败返回failure
        """
        from wxauto import uia
        
        wxlog.debug(f"打开独立窗口: {name}")
        
        # 先检查独立窗口是否已存在（使用UIAutomation直接查找）
        def check_window_exists(window_name):
            """使用UIAutomation检查独立窗口是否存在"""
            try:
                for window in uia.GetRootControl().GetChildren():
                    if window.ClassName == 'mmui::ChatSingleWindow' and window.Name == window_name:
                        wxlog.debug(f"[检测] 独立窗口已存在: {window_name}")
                        return True
            except:
                pass
            return False
        
        # 如果独立窗口已存在，直接返回成功
        if check_window_exists(name):
            wxlog.debug(f"独立窗口已打开：{name}")
            return WxResponse.success(data={'nickname': name})
        
        # 查找会话
        sessions = self.get_session()
        for session in sessions:
            if session.name == name:
                wxlog.debug(f"找到会话: {name}")
                
                # 添加重试机制，最多尝试5次（减少重试次数，因为等待时间增加了）
                max_retries = 5
                retry_count = 0
                
                while session.control.BoundingRectangle.height() and retry_count < max_retries:
                    # 双击尝试打开独立窗口
                    wxlog.debug(f"尝试双击打开独立窗口 (第{retry_count + 1}次)")
                    session.double_click()
                    time.sleep(1.0)  # 等待窗口打开（增加到1秒）
                    
                    # 检查独立窗口是否已打开
                    if check_window_exists(name):
                        wxlog.debug(f"独立窗口打开成功：{name}")
                        return WxResponse.success(data={'nickname': name})
                    
                    retry_count += 1
                
                # 最后再检查一次
                if check_window_exists(name):
                    wxlog.debug(f"独立窗口打开成功：{name}")
                    return WxResponse.success(data={'nickname': name})
                else:
                    wxlog.warning(f"尝试{max_retries}次后仍未能打开独立窗口：{name}")
                    return WxResponse.failure(f'无法打开独立窗口: {name}')
                    
        wxlog.debug(f"未找到会话: {name}")
        return WxResponse.failure('未找到会话')
    
    def go_top(self):
        wxlog.debug("回到会话列表顶部")
        self.control.MiddleClick()
        self.control.SendKeys('{Home}')

    def open_contact_manager(self):
        wxlog.debug("打开联系人管理")
        while not (contact_btn := self.control.ButtonControl(Name=self._lang('通讯录管理'))).Exists(0):
            self.go_top()
            self.control.WheelUp(wheelTimes=5)
            time.sleep(0.1)
        contact_btn.Click()


class SessionElement:
    def __init__(
            self, 
            control: Control, 
            parent: SessionBox, 
            debug_output: bool=True
        ):
        self.root = parent.root
        self.parent = parent
        self.control = control
        
        # 微信4.x适配：GetProgenyControl可能返回None
        progeny_control = self.control.GetProgenyControl(3)
        if progeny_control:
            # 微信3.x方式
            info_controls = [i for i in progeny_control.GetChildren() if i.ControlTypeName=='TextControl']
            self.name = info_controls[0].Name
            self.time = info_controls[-1].Name
        else:
            # 微信4.x：直接从control.Name解析
            # control.Name格式："联系人名 消息内容 时间"
            # 例如："longden [图片]  昨天 09:23"
            full_name = control.Name
            wxlog.debug(f"[DEBUG] SessionElement fallback parsing: {full_name}")
            # 简单解析：取第一个空格前的为名称
            parts = full_name.split(maxsplit=1)
            self.name = parts[0] if parts else full_name
            self.time = ""  # 微信4.x暂时无法解析时间
        self.content = (
            temp_control.Name 
            if (temp_control := control.GetProgenyControl(4, -1, control_type='TextControl')) 
            else None
        )
        self.ismute = (
            True
            if control.GetProgenyControl(4, 1, control_type='PaneControl')
            else False
        )
        self.isnew = (new_tag_control := control.GetProgenyControl(2, 2)) is not None
        self.new_count = 0
        if self.isnew:
            if new_tag_name := (new_tag_control.Name):
                try:
                    self.new_count = int(new_tag_name)
                    self.ismute = False
                except ValueError:
                    self.new_count = 999
            else:
                new_text = re.findall(self._lang('re_条数'), str(self.content))
                if new_text:
                    try:
                        self.new_count = int(re.findall(r'\d+', new_text[0])[0])
                    except ValueError:
                        self.new_count = 999
                    self.content = self.content[len(new_text[0])+1:]
                else: 
                    self.new_count = 1
                    

        self.info = {
            'name': self.name,
            'time': self.time,
            'content': self.content,
            'isnew': self.isnew,
            'new_count': self.new_count,
            'ismute': self.ismute,
        }

    def _lang(self, text: str) -> str:
        return self.parent._lang(text)
    
    def __repr__(self):
        content = str(self.content).replace('\n', ' ')
        if len(content) > 5:
            content = content[:5] + '...'
        return f"<wxauto Session Element({self.name} - {content})>"
    
    @property
    def ishide(self):
        return self.control.BoundingRectangle.height() == 0
    
    def roll_into_view(self):
        RollIntoView(self.control.GetParentControl(), self.control)

    # @uilock
    def _click(self, right: bool=False, double: bool=False):
        self.roll_into_view()
        if right:
            self.control.RightClick()
        elif double:
            self.control.DoubleClick()
        else:
            self.control.Click()

    def click(self):
        self._click()

    def right_click(self):
        self._click(right=True)

    def double_click(self):
        self._click()
        self._click(double=True)

    # @uilock
    def delete(self):
        RollIntoView(self.control.GetParentControl(), self.control)
        self.control.RightClick()
        menu = CMenuWnd(self.parent)
        menu.select('删除聊天')
        dialog = self.root.PaneControl(ClassName='WeUIDialog')
        if dialog.Exists(5):
            dialog.ButtonControl(Name='删除').Click()
            return WxResponse.success()
        return WxResponse.failure('删除聊天失败')

    # @uilock
    def hide(self):
        if self.control.BoundingRectangle.height():
            RollIntoView(self.control.GetParentControl(), self.control)
            self.control.RightClick()
            menu = CMenuWnd(self.parent)
            return menu.select('不显示聊天')
        return WxResponse.success()

    # @uilock
    def switch(self, double_click: bool = False):
        if self.control.BoundingRectangle.height():
            if double_click:
                self.double_click()
            else:
                self.click()
        else:
            self.parent.switch_chat(self.name, double_click=double_click)

    def select_option(self, option: str, wait=0.3):
        self.roll_into_view()
        self.control.RightClick()
        time.sleep(wait)
        menu = CMenuWnd(self.parent)
        return menu.select(option)
    
class SearchResultElement:
    def __init__(self, control):
        self.control = control
        self.type = self.control.ControlTypeName.replace('Control', '').lower()
        self.text = self.control.Name
        if self.type == 'pane':
            if (textcontrol := self.control.TextControl()).Exists(0):
                self.text = textcontrol.Name

    def __repr__(self):
        return f'<wxauto Session Search Result [{self.type}]({self.text})>'

    def get_all_text(self):
        return [text for i in self.control.FindAll() if (text := i.Name)]
    
    def click(self):
        RollIntoView(self.control.GetParentControl(), self.control)
        self.control.Click()

    def close(self):
        self.control.SendKeys('{Esc}')