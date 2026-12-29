# 頻出処理を問題設定から選ぶ

[全API一覧](../README.md#ライブラリ一覧) / [DP・DFSの詳しいガイド](dp_dfs.md)

標準入力から動く代表例は各クラス・関数の直下にあります。クラスの各メソッドに同じ入出力を繰り返さず、ここでは選び方と組合せ方を説明します。引数の添字は0始まり、区間は半開区間です。

## 1. いもす法：更新を最後にまとめて反映する

実装：[imos.py](../mogura/imos.py)

| 問題設定 | 選ぶもの |
|---|---|
| 多数の区間に値を加え、最後の各位置の値だけ知りたい | `MoguraImos(n)` |
| 多数の長方形に値を加え、最後の各マスの値だけ知りたい | `MoguraImos2D(h,w)` |
| 値が変化しない配列の区間和・長方形和を何回も取得したい | 既存の累積和・`MoguraPrefixSum2D` |
| 更新の途中で区間の結果を何回も取得したい | Fenwick Treeや遅延セグメント木 |

`add`は差分の端だけを更新します。`build`で差分を累積して、すべての位置の最終値を求めます。更新Q回ごとに`build`するとO(NQ)になるため、基本は全更新後の1回です。返した配列と内部差分は別で、追加更新後に再度buildすることもできます。

入力が1始まり閉区間L〜Rなら`add(L-1,R,x)`。2次元の上下左右も同じ変換です。密な配列なので、座標の上限が大きい場合はそのままメモリを確保しません。

座標圧縮を使う場合、更新の両端を集めて昇順にし、隣り合う元座標の間を1マスとします。区間の長さを求めるときは`coordinates[i+1]-coordinates[i]`を掛けます。圧縮後のマス数と元の長さは異なります。

## 2. 尺取り法：条件を満たす窓を維持する

実装：[window.py](../mogura/window.py)、既存の[range_utils.py](../mogura/range_utils.py)

| 数えたいもの | APIと条件 |
|---|---|
| 種類数がK以下の区間数・最長長 | `mogura_subarrays_distinct_leq(a,K)`。文字列や負数も可 |
| 種類数がちょうどK | 上記の個数(K)−個数(K−1) |
| 指定した全種類を含む区間数 | `mogura_subarrays_cover(a,required)`。requiredの重複は無視 |
| 和がK以下の区間数・最長長 | `mogura_subarrays_sum_leq(a,K)`。要素がすべて非負 |
| 負数を含む配列で和がK以下 | 和の尺取り法は不可。後述の累積和＋Fenwick Tree |

種類数が多すぎれば左端を削ると、種類数は増えません。全種類を含む区間なら、右端を伸ばしても条件は壊れません。この単調性があるため、左右の端が後戻りせずO(N)で処理できます。条件だけを無造作に置き換えると単調性が壊れるので注意してください。

## 3. 順序付き多重集合：現在の値から直前・直後を探す

実装：[ordered_multiset.py](../mogura/ordered_multiset.py)

```python
from mogura.ordered_multiset import MoguraSortedMultiset
s = MoguraSortedMultiset([2, 2, 5])
s.add(4)
assert s.ge(3) == 4       # 3以上で最小
assert s.lt(4) == 2       # 4未満で最大
assert s[1] == 2         # 0始まり1番目。重複も別々に数える
assert s.bisect_right(2) == 2  # 2以下の個数
assert s.discard(2)      # 2を1個だけ削除
assert s.count(2) == 1
```

| 操作 | 意味 |
|---|---|
| `add(x)` | 1個追加。集合として使うなら存在しないときだけ追加 |
| `discard(x)` | 1個削除。削除できたかをboolで返す |
| `lt/le/gt/ge(x)` | x未満/以下/超/以上で最も近い値。なければNone |
| `s[k]` | 0始まりk番目。負添字可。範囲外はIndexError |
| `bisect_left/right(x)` | x未満/以下の個数。挿入位置としても使える |
| `count(x)` / `len(s)` | xの個数 / 全要素の個数 |

平衡木ではなく、外部パッケージ不要の平方分割版です。更新・順位・k番目は償却または最悪O(√N)、前後の値の取得はO(log N)。リストへの毎回の挿入O(N)を避けますが、すべての操作がO(log N)になるわけではありません。将来追加される値を先読みできる場合は、座標圧縮＋Fenwick Treeを選ぶ方法もあります。

### 重複を除くならMoguraSortedSet

実装：[ordered_set.py](../mogura/ordered_set.py)

「値を追加・削除しながら、小さい順で管理する」点は多重集合と同じですが、同じ値は1個だけ保持します。例えば、未使用の番号や異なる座標の左右の点を探す問題に使えます。

```python
from mogura.ordered_set import MoguraSortedSet

s = MoguraSortedSet([2, 2, 5])
assert list(s) == [2, 5]      # 初期値の重複も除く
assert not s.add(2)          # 登録済みなので追加しない
assert s.add(4)              # 新しい値なら追加成功
assert list(s) == [2, 4, 5]
assert s[1] == 4             # 異なる値の小さい方から2番目
assert s.ge(3) == 4          # 3以上の最小値
assert s.lt(4) == 2          # 4未満の最大値
assert s.discard(2)
assert 2 not in s            # 1回の削除でなくなる
```

| 選び方 | MoguraSortedMultiset | MoguraSortedSet |
|---|---|---|
| 同じ値を2回追加 | 2個保持 | 1個保持 |
| `add(x)`の戻り値 | `None` | 新規追加なら`True`、登録済みなら`False` |
| `count(x)` | 重複数 | 0か1 |
| K番目・順位 | 重複も数える | 異なる値だけ数える |

`discard`、`lt/le/gt/ge`、`s[k]`、`bisect_left/right`は同じ書き方です。追加・削除は償却O(√N)、順位・K番目はO(√N)、前後検索はO(log N)。外部の`sortedcontainers.SortedSet`と全機能が同じではなく、集合演算・スライス・`pop`・`key`指定はありません。

提出用には`python3 tools/bundle.py ordered_set --main main.py --source-ref <公開済みSHA> --output submission.py`で展開できます。依存する`ordered_multiset`も自動で含まれます。手動コピーなら両ファイルのコードとSourceコメントを残してください。

## 4. 累積和＋数え上げ：負数があっても区間を数える

実装：[prefix_count.py](../mogura/prefix_count.py)

- `mogura_count_subarrays_sum(a,K)`：和がKの非空区間数。期待O(N)。
- `mogura_count_subarrays_divisible(a,M)`：和が正整数Mの倍数の非空区間数。期待O(N)。
- `mogura_count_subarrays_sum_between(a,L,R)`：L以上R以下の和の非空区間数。O(N log N)。

すべて負数を含む配列に対応します。区間の値の列挙や最大長は返しません。和の範囲L〜Rは両端を含む条件であり、配列添字の半開区間とは区別します。

先頭0付き累積和Sにより、区間和を`S[r]-S[l]`へ変換します。右端rを固定して、それまでの左端lの候補を数えます。

| 条件 | 以前の累積和に必要な条件 | 管理方法 |
|---|---|---|
| 区間和がK | `S[l] == S[r]-K` | 辞書の頻度 |
| 区間和がMの倍数 | `S[l]%M == S[r]%M` | 剰余の頻度 |
| 区間和がL〜R | `S[r]-R <= S[l] <= S[r]-L` | 座標圧縮＋Fenwick Tree |

「現在の累積和を登録してから数える」と、空区間を混ぜる場合があります。これらの実装は先に数えてから登録しています。

## 区間集合・イベント・スケジューリングの違い

| 必要な処理 | API | 注意 |
|---|---|---|
| 区間を追加・削除し、その時点の被覆長を知る | `MoguraIntervalSet` | 和集合。重複回数・色は保持しない |
| 同じ値の重複を除き、区間ごとの種類数を知る | `mogura_distinct_cover_segments` | オフライン。ラベルごとの有効回数を持つ |
| 重ならない区間を最大個数選ぶ | `mogura_interval_schedule` | 重み最大には未対応 |

実装：[interval_set.py](../mogura/interval_set.py)、[sweep.py](../mogura/sweep.py)

区間集合では、`add(l,r)`は新規に被覆した長さ、`discard(l,r)`は被覆から外れた長さを返します。現在の全被覆長は`covered_length`です。重複追加した区間を1回削除すると、指定部分の被覆自体を取り除きます。参照カウントを減らす操作ではありません。

イベント走査では、同時刻に起きる追加・削除をすべて処理してから、その座標から次の座標までの種類数を確定させます。同じラベルが2回追加されても2種類にはしません。戻り値は区間と種類数の列なので、各位置を展開せず、区間長を掛けて合計することもできます。

区間スケジューリングは終了時刻順の貪欲法です。半開区間なので[1,3)と[3,5)は両方選べます。1始まりの整数の閉区間は[L-1,R)へ変換できます。

## 中央値と絶対値の和

実装：[median.py](../mogura/median.py)

`MoguraMedian.add(x)`で値を追加し、`median()`で中央値、`absolute_sum()`で中央値mからの距離Σ|x-m|を取得します。偶数個では小さい方の中央値です。小数の平均にはしません。空集合の中央値取得は例外ですが、距離の和は0です。

「Σ|x-c|を最小にするc」は中央値で選べるため、座標の代表点・移動費用にも使えます。値の削除や、変動する上位K個の和はこのクラスには含まれません。

## 関数グラフのサイクル検出

[実装](../mogura/functional_graph.py) / [サイクル上の頂点数を出力する例](../examples/functional_graph.py)

各頂点から出る辺がちょうど1本の有向グラフを関数グラフ（Functional Graph）と呼びます。行き先を0始まりの配列で渡すと、`mogura_functional_graph`が時間・領域ともにO(N)で次の3つを返します。

| 戻り値 | 使い方 |
|---|---|
| `is_cycle` | `is_cycle[v]`で頂点vがサイクル上にあるか判定し、`sum(is_cycle)`で該当する頂点を数える |
| `cycles` | `len(cycles)`でサイクル数、`[len(c) for c in cycles]`でそれぞれの長さを求める |
| `distance` | `distance[v]`で頂点vからサイクルに入るまでの移動回数を調べる。サイクル上なら0 |

```python
from mogura.functional_graph import mogura_functional_graph

# 1始まりの行き先を読み込むときに1を引く。
a = [2, 3, 4, 5, 6, 4, 8, 7]
is_cycle, cycles, distance = mogura_functional_graph([x - 1 for x in a])
assert sum(is_cycle) == 5
assert cycles == [[3, 4, 5], [6, 7]]
assert distance == [3, 2, 1, 0, 0, 0, 0, 0]

# 元の頂点番号で表示する場合だけ1を足す。
assert [[v + 1 for v in c] for c in cycles] == [[4, 5, 6], [7, 8]]
```

入次数0の頂点はサイクルに含まれないので、その頂点と出ていく辺を順に取り除きます。残った頂点はどれも出次数が1で、入次数は1以上です。辺の本数は頂点数と等しいので、入次数もすべて1です。そこで未訪問の頂点から辺をたどれば、サイクルを1つずつ取り出せます。自己ループも長さ1のサイクルとして扱います。

削除した頂点を逆順に処理すると、行き先の距離が先に確定するため、`distance[v] = distance[nxt[v]] + 1`で各頂点の距離が求まります。

**プレゼント交換への応用**　各参加者から、希望する品の持ち主へ辺を張ります。入次数0の人が持ってきた品は誰も希望していないので、本人が受け取るしかありません。本人とその出辺を取り除き、同じ操作を繰り返します。残ったサイクルでは全員が同時に希望品を受け取れるので、答えは`sum(is_cycle)`です。

## ダブリング：行き先が1つ決まる移動を大量に繰り返す

実装：[doubling.py](../mogura/doubling.py)

`MoguraDoubling(next_vertices,max_steps)`を作り、`jump(v,K)`でK回後の頂点を求めます。自己ループ・閉路があっても利用可能です。各問合せのKは初期化時のmax_steps以下とします。

`values`を指定すれば、`fold(v,K)`が移動後の頂点と累積量を返します。値は出発頂点で得る1回分です。到着時の値を足したければ、`values[v]=reward[next_vertices[v]]`を渡します。

| 集約したいもの | op | identity |
|---|---|---|
| 和 | 省略、または`lambda a,b:a+b` | 0 |
| 最小 | `min` | `float('inf')` |
| 最大 | `max` | `float('-inf')` |
| XOR | `lambda a,b:a^b` | 0 |

前処理・メモリはO(N log K)。Kの上限が非常に大きい・始点が少ない場合は、訪問位置を記録して尾と閉路を分ける方法も候補です。全サイクルの列挙や、各頂点からサイクルまでの距離には上の`mogura_functional_graph`を使えます。

## BFS：グリッドと追加の状態

実装：[graph_patterns.py](../mogura/graph_patterns.py)、既存の[graph.py](../mogura/graph.py)

壁あり上下左右移動は`mogura_grid_bfs(grid,[(r,c)])`、複数始点なら始点リストを増やします。返すのは距離行列、到達不能は-1です。

「同じ頂点に着いても、次にできることが変わる」なら頂点以外の状態が必要です。例えば、偶数回移動して目的地へ行く問題では `(頂点,移動回数の偶奇)` を頂点としてBFSします。

```python
from mogura.graph import mogura_bfs
# graphは元の無向/有向グラフ、nは頂点数。状態番号は2*v+parity。
expanded = [[] for _ in range(2 * n)]
for v in range(n):
    for to in graph[v]:
        for parity in range(2):
            expanded[2*v + parity].append(2*to + (parity ^ 1))
distance, parent = mogura_bfs(expanded, 2 * start)
answer = distance[2 * goal]  # 偶数回で到着。到達不能なら-1。
```

鍵の所持なら所持bit、方向制約なら直前の方向などを状態にします。状態数×辺数・メモリの増加も見積もります。重みが0/1なら0–1 BFS、一般の非負重みならDijkstraへ切り替えます。

二部グラフ判定は`mogura_bipartite(graph)`。全成分を調べ、成功なら0/1の色リスト、失敗なら奇閉路を復元します。二部マッチングとは別の機能です。
