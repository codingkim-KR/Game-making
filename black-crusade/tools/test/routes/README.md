Per-chapter autopilot steps for tools/test/flow.js. One file per chapter (c3.js, c4.js, …):

```js
module.exports = {
  route: { c3_hagen: [{ fight: 'hagen', flag: 'hagen_down', trigger: true }] },
  menu: { '패널 제목': '고를 항목 글자' },
};
```
Step kinds are the ones flow.js already understands (fight / talk / flag / walk / wait / portal / go / act / near …, with when / unless conditions).
