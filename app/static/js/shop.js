// 假设从后端传来的英雄数据
const champions = [
    {
        name: '亚托克斯',
        title: '暗裔剑魔',
        region: '诺克萨斯',
        blueEssencePrice: 4800,
        rpPrice: 3500
    },
    {
        name: '亚索',
        title: '疾风剑豪',
        region: '艾欧尼亚',
        blueEssencePrice: 1350,
        rpPrice: 2000
    }
    // 可以继续添加更多英雄
];

function renderChampions() {
    const container = document.getElementById('champions-container');
    champions.forEach(champion => {
        const card = document.createElement('div');
        card.classList.add('card');
        const imagePath = `../static/img/champions/${champion.title}.webp`;
        card.innerHTML = `
            <img src="${imagePath}" alt="${champion.name}">
            <div class="card-content">
                <div class="card-title">${champion.title} ${champion.name}</div>
                <div class="price">蓝色精粹: ${champion.blueEssencePrice} | 点券: ${champion.rpPrice}</div>
                <div class="buttons">
                    <button class="btn btn-blue-essence" onclick="buyHero('${champion.name}', 'BE')">用精粹购买</button>
                    <button class="btn btn-rp" onclick="buyHero('${champion.name}', 'RP')">用点券购买</button>
                </div>
            </div>
        `;
        container.appendChild(card);
    });
}

// 页面加载完毕后渲染英雄
window.onload = function() {
    renderChampions();
};

// 示例的购买英雄函数
function buyHero(name, currency) {
    alert(`购买英雄: ${name}, 使用: ${currency === 'BE' ? '蓝色精粹' : '点券'}`);
}
