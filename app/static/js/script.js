
// 4. 召唤师技能
const summonerSpells = [
    {
        id: 301,
        name: '闪现',
        image: 'https://game.gtimg.cn/images/lol/act/img/spell/SummonerFlash.png',
        description: '使你的英雄朝着指针方向瞬间传送一小段距离。'
    },
    {
        id: 302,
        name: '引燃',
        image: 'https://game.gtimg.cn/images/lol/act/img/spell/SummonerDot.png',
        description: '点燃一名敌方英雄，在5秒里造成真实伤害，并减少其治疗效果。'
    },
    {
        id: 303,
        name: '治疗术',
        image: 'https://game.gtimg.cn/images/lol/act/img/spell/SummonerHeal.png',
        description: '为你和附近的一名盟友恢复生命值，并为你们提供短暂的移动速度加成。'
    },
    {
        id: 304,
        name: '净化',
        image: 'https://game.gtimg.cn/images/lol/act/img/spell/SummonerBoost.png',
        description: '移除你的英雄身上的所有控制效果，并减少短时间内再次受到的控制效果的持续时间。'
    },
    {
        id: 305,
        name: '屏障',
        image: 'https://game.gtimg.cn/images/lol/act/img/spell/SummonerBarrier.png',
        description: '为你的英雄提供一个短时间内吸收伤害的护盾。'
    },
    {
        id: 306,
        name: '虚弱',
        image: 'https://game.gtimg.cn/images/lol/act/img/spell/SummonerExhaust.png',
        description: '削弱一名敌方英雄，使其移动速度和造成的伤害大幅降低。'
    },
    {
        id: 307,
        name: '幽灵疾步',
        image: 'https://game.gtimg.cn/images/lol/act/img/spell/SummonerHaste.png',
        description: '在短时间内大幅提升你的移动速度，并使你能够无视单位碰撞。'
    },
    {
        id: 308,
        name: '传送',
        image: 'https://game.gtimg.cn/images/lol/act/img/spell/SummonerTeleport.png',
        description: '在一段引导时间后，将你的英雄传送到地图上的一个友方建筑物、守卫或小兵处。'
    },
    {
        id: 309,
        name: '清晰术',
        image: 'https://game.gtimg.cn/images/lol/act/img/spell/SummonerMana.png',
        description: '恢复你的英雄的法力值，并为附近的盟友恢复一部分法力值。'
    },
    {
        id: 310,
        name: '惩戒',
        image: 'https://game.gtimg.cn/images/lol/act/img/spell/SummonerSmite.png',
        description: '对一只野怪或敌方小兵造成大量真实伤害。'
    },
    {
        id: 311,
        name: '标记',
        image: 'https://game.gtimg.cn/images/lol/act/img/spell/SummonerSnowball.png',
        description: '朝目标敌人投掷一枚雪球，如果命中目标，则可以再次激活该技能来突进至目标位置。'
    }
];


// 页面初始化
document.addEventListener('DOMContentLoaded', () => {
    // 初始化导航栏点击事件
    const navLinks = document.querySelectorAll('.nav-links li');
    const contentSections = document.querySelectorAll('.content-section');

    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            // 更新导航栏激活状态
            navLinks.forEach(nav => nav.classList.remove('active'));
            link.classList.add('active');

            // 显示对应的内容区域
            const target = link.getAttribute('data-target');
            contentSections.forEach(section => {
                if (section.id === target) {
                    section.classList.add('active');
                } else {
                    section.classList.remove('active');
                }
            });
        });
    });

    // 渲染各个部分的数据
    renderChampions();
    renderSkins();
    // renderRunePages();
    renderSummonerSpells();
    renderItems(equipments);
});

// 渲染已拥有的英雄
function renderChampions() {
    const container = document.getElementById('champions-container');
    ownedChampions.forEach(champion => {
        const card = document.createElement('div');
        card.classList.add('card');
        const imagePath = `../static/img/champions/${champion.title}.webp`;
        card.innerHTML = `
            <img src="${imagePath}" alt="${champion.name}">
            <div class="card-content">
                <h3 class="card-title">${champion.title} - ${champion.name}</h3>
                <p class="card-description">归属：${champion.region}</p>
                
            </div>
        `;

        container.appendChild(card);
    });
}

// 渲染已拥有的皮肤
function renderSkins() {
    const container = document.getElementById('skins-container');
    ownedSkins.forEach(skin => {
        const card = document.createElement('div');
        card.classList.add('card');
         const imagePath = `../static/img/skins/${skin.skin_name}.jpg`;
         // 格式化日期
        const acquisitionDate = new Date(skin['acquisition']);
        const formattedDate = acquisitionDate.toISOString().split('T')[0];
        card.innerHTML = `
            <img src="${imagePath}" alt="${skin.skin_name}">
            <div class="card-content">
                <h3 class="card-title">${skin.skin_name}</h3>
                <p class="card-description">获取时间：${formattedDate}</p>
                
            </div>
        `;

        container.appendChild(card);
    });
}

// // 渲染符文页
document.addEventListener("DOMContentLoaded", () => {
    fetch('/api/rune-pages')
        .then(response => response.json())
        .then(data => {
            const container = document.getElementById('rune-pages-container');

            data.forEach(page => {
                const pageDiv = document.createElement('div');
                pageDiv.classList.add('rune-page');

                // 主符文系图片路径
                const pageImagePath = `../static/img/runes/${page['name']}系.webp`;

                pageDiv.innerHTML = `
                    <img src="${pageImagePath}" alt="${page.name}系">
                    <h3>${page.name}</h3>
                    ${page['runes'].map(rune => {
                        // 基石符文图片路径
                        const runeImagePath = `../static/img/runes/${rune.name}.webp`;
                        return `
                            <div>
                                <img src="${runeImagePath}" alt="${rune.name}">
                                <h4>${rune.name}</h4>
                                <p>${rune.description}</p>
                            </div>
                        `;
                    }).join('')}
                `;

                container.appendChild(pageDiv);
            });
        })
        .catch(error => {
            console.error('Error fetching rune pages:', error);
        });
});


// 渲染召唤师技能
function renderSummonerSpells() {
    const container = document.getElementById('spells-container');
    console.log('Rendering summoner spells:', summonerSpells);
    summonerSpells.forEach(spell => {
        const card = document.createElement('div');
        card.classList.add('card');

        card.innerHTML = `
            <img src="${spell.image}" alt="${spell.name}">
            <div class="card-content">
                <h3 class="card-title">${spell.name}</h3>
                <p class="card-description">${spell.description}</p>
            </div>
        `;

        container.appendChild(card);
    });
}


// 渲染装备卡片
function renderItems(items) {
    const container = document.getElementById('items-container');
    container.innerHTML = ''; // 清空容器

    items.forEach(item => {
        const card = document.createElement('div');
        card.classList.add('card', 'item'); // 确保添加 'item' 类名

        const imagePath = `../static/img/equipments/${item.name}.png`;
        card.innerHTML = `
            <img src="${imagePath}" alt="${item.name}">
            <div class="card-content">
                <h3 class="card-title">${item.name}</h3>
                <p class="card-price">金币: ${item['price']}</p>
                <p class="card-description">${item.description}</p>
            </div>
        `;

        // 创建属性容器
        const attributesContainer = document.createElement('div');
        attributesContainer.classList.add('card-attributes');

        // 定义属性数组
        const attributes = [
            { label: '生命值', value: item.health },
            { label: '攻击力', value: item.attack_damage },
            { label: '法术强度', value: item.ability_power },
            { label: '护甲', value: item.armor },
            { label: '魔法抗性', value: item.magic_resistance },
            { label: '攻击速度', value: item.attack_speed ? `${item.attack_speed}%` : null },
            { label: '暴击几率', value: item['critical_chance'] ? `${item['critical_chance']}%` : null },
            { label: '技能急速', value: item.cooldown_reduction ? `${item.cooldown_reduction}` : null },
            { label: '生命偷取', value: item.lifesteal ? `${item.lifesteal}%` : null },
            { label: '护甲穿透', value: item.armor_penetration ? `${item.armor_penetration}%` : null },
            { label: '法术穿透', value: item.magic_penetration ? `${item.magic_penetration}%` : null },
            { label: '移动速度', value: item.movement_speed ? `${item.movement_speed}%` : null },
            { label: '韧性', value: item.tenacity ? `${item.tenacity}%` : null },
            { label: '穿甲', value: item['flat_armor_penetration'] }
        ];

        // 仅显示非空的属性
        attributes.forEach(attr => {
            if (attr.value !== null) {
                const attrElement = document.createElement('p');
                attrElement.classList.add('card-attribute');
                attrElement.textContent = `${attr.label}: ${attr.value}`;
                attributesContainer.appendChild(attrElement);
            }
        });

        // 将属性容器添加到卡片
        card.querySelector('.card-content').appendChild(attributesContainer);

        // 将卡片添加到容器
        container.appendChild(card);
    });
}


// 事件监听器
document.querySelectorAll('#filters input[type="checkbox"]').forEach(checkbox => {
    checkbox.addEventListener('change', () => {
        // 如果有任何筛选条件被勾选，则应用筛选
        if (Array.from(document.querySelectorAll('#filters input[type="checkbox"]')).some(cb => cb.checked)) {
            applyFilters();
        } else {
            // 如果没有筛选条件被勾选，则显示所有装备
            renderItems(equipments);
        }
    });
});
function applyFilters() {
    const filters = {
        health: document.getElementById('filter-health').checked,
        attack_damage: document.getElementById('filter-attack-damage').checked,
        ability_power: document.getElementById('filter-ability-power').checked,
        armor: document.getElementById('filter-armor').checked,
        magic_resistance: document.getElementById('filter-magic-resistance').checked,
        attack_speed: document.getElementById('filter-attack-speed').checked,
        crit_chance: document.getElementById('filter-crit-chance').checked,
        cooldown_reduction: document.getElementById('filter-cooldown-reduction').checked,
        lifesteal: document.getElementById('filter-lifesteal').checked,
        armor_penetration: document.getElementById('filter-armor-penetration').checked,
        magic_penetration: document.getElementById('filter-magic-penetration').checked,
        movement_speed: document.getElementById('filter-movement-speed').checked,
        tenacity: document.getElementById('filter-tenacity').checked,
        fixed_armor_penetration: document.getElementById('filter-fixed-armor-penetration').checked
    };

    const filteredItems = equipments.filter(item => {
        return (!filters.health || item.health > 0) &&
               (!filters.attack_damage || item.attack_damage > 0) &&
               (!filters.ability_power || item.ability_power > 0) &&
               (!filters.armor || item.armor > 0) &&
               (!filters.magic_resistance || item.magic_resistance > 0) &&
               (!filters.attack_speed || item.attack_speed > 0) &&
               (!filters.crit_chance || item['critical_chance'] > 0) &&
               (!filters.cooldown_reduction || item.cooldown_reduction > 0) &&
               (!filters.lifesteal || item.lifesteal > 0) &&
               (!filters.armor_penetration || item.armor_penetration > 0) &&
               (!filters.magic_penetration || item.magic_penetration > 0) &&
               (!filters.movement_speed || item.movement_speed > 0) &&
               (!filters.tenacity || item.tenacity > 0) &&
               (!filters.fixed_armor_penetration || item['flat_armor_penetration'] > 0);
    });

    // 更新UI
    renderItems(filteredItems);
}
// 重置按钮事件监听器
document.getElementById('reset-filters').addEventListener('click', () => {
    // 取消所有筛选条件
    document.querySelectorAll('#filters input[type="checkbox"]').forEach(cb => cb.checked = false);
    // 显示所有装备
    renderItems(equipments);
});

// 页面加载时初始化过滤器状态
document.addEventListener('DOMContentLoaded', () => {
    // 显示所有装备
    renderItems(equipments);
});


let ownedChampions = [];
let ownedSkins = [];

// Fetch owned champions from the backend
fetch('/api/owned-champions')
    .then(response => response.json())
    .then(data => {
        ownedChampions = data;
        renderChampions(); // Render champions
    })
    .catch(error => console.error('Error fetching champions:', error));

// Fetch owned skins from the backend
fetch('/api/owned-skins')
    .then(response => response.json())
    .then(data => {
        ownedSkins = data;
        renderSkins(); // Render skins
    })
    .catch(error => console.error('Error fetching skins:', error));

let equipments = [

];
fetch('/api/all-equipments')
    .then(response => response.json())
    .then(data => {
        equipments = data;
        renderItems(equipments);
    })
    .catch(error => console.error('Error fetching equipments:', error));

