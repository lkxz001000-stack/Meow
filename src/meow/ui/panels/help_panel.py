"""游戏说明面板

详细阐述游戏规则、属性计算公式和玩法指南。
"""

from PySide6.QtWidgets import QDialog, QVBoxLayout, QTextBrowser, QPushButton
from PySide6.QtCore import Qt


HELP_TEXT = """
<h2>Meow - 猫猫挂机养成</h2>

<h3>🎮 基本玩法</h3>
<p>照顾你的猫咪，让它们保持饱食、快乐和健康。
状态良好的猫咪会自动为你产出金币和经验值！</p>

<h3>🐱 猫咪属性</h3>
<ul>
<li><b>饱食度</b>：随时间自然衰减，通过喂食补充。过低会影响心情和健康。</li>
<li><b>心情值</b>：随时间缓慢下降，通过玩耍、抚摸提升。过低会降低健康。</li>
<li><b>健康值</b>：当饱食度和心情值同时低于 30 时开始下降。归零时猫咪离世。</li>
</ul>

<h3>⭐ 星级系统</h3>
<p>当猫咪的健康值 ≥ 60 且心情值 ≥ 60 时，随时间积累星级经验。</p>
<p>星级从 1★ 到 5★，达到 5★ 的猫咪可以送入喵星。</p>

<h3>🌟 喵星</h3>
<p>将 5★ 猫咪送入喵星后，所有猫咪的金币产出 +0.25%（最多 100 只）。</p>

<h3>💰 金币</h3>
<p>产出公式：0.5 × 星级 × (健康+心情)/200 × (1 + 喵星加成) 每秒</p>
<p>用途：购买猫咪、道具、栏位和仓库扩容。</p>

<h3>📈 玩家等级</h3>
<p>拥有状态良好的猫咪时，随时间积累玩家经验。
升级解锁新品种、新道具和栏位购买权。最高等级 10 级。</p>

<h3>📦 仓库</h3>
<p>存放食物、玩具和药品。初始 10 格，可通过商店扩容。</p>

<h3>📖 图鉴</h3>
<p>记录你曾拥有和使用过的猫咪品种与物品。</p>

<h3>💡 小贴士</h3>
<ul>
<li>别忘了定期喂食和陪伴猫咪！忽视会导致猫咪离世。</li>
<li>抚摸是免费的，可以随时用来提升心情。</li>
<li>每 60 秒自动存档一次。</li>
</ul>
"""


class HelpPanel(QDialog):
    """游戏说明面板"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("游戏说明")
        self.setMinimumSize(500, 500)
        self.setStyleSheet("QDialog { background-color: #FFF8F0; }")
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        text = QTextBrowser()
        text.setHtml(HELP_TEXT)
        text.setStyleSheet("""
            QTextBrowser {
                background: #FFF;
                border: 1px solid #E0D0C0;
                border-radius: 8px;
                padding: 12px;
                font-size: 13px;
                color: #333;
            }
        """)
        layout.addWidget(text)

        btn_close = QPushButton("关闭")
        btn_close.setStyleSheet("background-color: #E0D0C0; color: #5D4037; border-radius: 8px; padding: 8px 20px;")
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignmentFlag.AlignCenter)
