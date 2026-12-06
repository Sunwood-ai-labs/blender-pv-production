<script setup>
import { useData, withBase } from 'vitepress'
import { computed } from 'vue'

const { lang } = useData()
const ja = computed(() => lang.value === 'ja')
const route = (page) => withBase(`${ja.value ? '/ja' : ''}/${page}.html`)
const github = 'https://github.com/Sunwood-ai-labs/blender-pv-production'
const cuts = [
  [0, 3, 'Light sweep', '光の走査'], [3, 5.5, 'Macro', '機構の接写'],
  [5.5, 10, 'Breakdown', 'ワイヤーとクレイ'], [10, 13, 'Profile', '側面'],
  [13, 15.5, 'Wake', '船尾と航跡'], [15.5, 20, 'Final pullback', '引きとタイトル'],
]
</script>

<template>
  <div class="pv-home">
    <section class="pv-intro" aria-labelledby="pv-title">
      <div>
        <p class="pv-kicker">BLENDER PV PRODUCTION</p>
        <h1 v-if="ja" id="pv-title">製品PVをつくる。<br>工程を検証する。</h1>
        <h1 v-else id="pv-title">Build a product film you can reproduce.</h1>
        <p class="pv-description">{{ ja ? 'Codexメタスキルで元の指示をカットと検証項目に落とし込み、Blenderで試写を作り、FFmpegで完成版まで組み立てます。' : 'Turn a source brief into shots and QA criteria with a Codex skill, render previews in Blender, and assemble the film with FFmpeg.' }}</p>
        <div class="pv-actions">
          <a class="pv-primary" :href="route('guide')">{{ ja ? '試写を作る' : 'Render a preview' }}</a>
          <a class="pv-secondary" :href="github">{{ ja ? 'GitHubでコードを見る' : 'View source on GitHub' }}</a>
        </div>
      </div>
      <section class="pv-case" :aria-label="ja ? 'バンガードのカット構成' : 'Vanguard shot plan'">
        <header>
          <p>VANGUARD · R06</p>
          <h2>{{ ja ? '20秒のカット構成' : 'The 20-second edit' }}</h2>
        </header>
        <div class="pv-strip" aria-hidden="true">
          <span v-for="([start, end]) in cuts" :key="start" :style="{ flexGrow: end - start }" />
        </div>
        <ol class="pv-cuts">
          <li v-for="([start, end, en, jp]) in cuts" :key="start">
            <span>{{ start }}–{{ end }}s</span><span>{{ ja ? jp : en }}</span>
          </li>
        </ol>
        <a :href="route('case')">{{ ja ? '作例と評価結果を見る' : 'See the case and review results' }} →</a>
      </section>
    </section>
    <section class="pv-paths" :aria-label="ja ? '使い方と根拠' : 'How to use it and what was verified'">
      <article>
        <h2>{{ ja ? 'Codexに導入' : 'Install the skill' }}</h2>
        <p>{{ ja ? '元の指示と承認済み変更を台帳で追跡。dream-loopを指定したら、修正後の再評価も記録します。' : 'Track the brief and approved changes. When you request Dream Loop, record a second review after revising the film.' }}</p>
        <a :href="`${github}/tree/main/skills/blender-pv-production`">{{ ja ? 'メタスキルを見る' : 'Open the meta skill' }} →</a>
      </article>
      <article>
        <h2>{{ ja ? '再現を検証' : 'Check the reproduction' }}</h2>
        <p>{{ ja ? '元STLから試写を作成。保存済み600フレームから組み直したMP4は配信版とSHA-256が一致しました。' : 'Fresh previews rendered from the source STL. The edit rebuilt from 600 archived frames matched the delivered MP4’s SHA-256.' }}</p>
        <a :href="`${github}/blob/main/QA.md`">{{ ja ? '検証範囲を読む' : 'Read the verification scope' }} →</a>
      </article>
    </section>
  </div>
</template>
