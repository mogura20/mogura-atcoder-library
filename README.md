# mogura-atcoder-library

Pythonの競技プログラミング用ライブラリ。関数・クラス名に`mogura`を入れ、内部変数は意味の分かる名前にしています。日本語の説明、差し替え可能な演算、使用例、ランダム差分テストを用意しています。

外部パッケージ不要、Python 3.9以上。AtCoderへの提出は必要なコードを1ファイルへコピーします。`mogura`というパッケージがジャッジ環境へインストールされているわけではありません。

**[ヒューリスティック問題の心得（AHC早見表）](docs/heuristic_mindset.md)** — 問題の特徴から、考察と候補アルゴリズムを選ぶ。

## 最初の使い方

```sh
git clone https://github.com/mogura20/mogura-atcoder-library.git
cd mogura-atcoder-library
python3 -m unittest discover -s tests -v
```

練習時はリポジトリ直下で、例えば次のように使います。

```python
from mogura.dsu import MoguraDSU

uf = MoguraDSU(5)
uf.merge(0, 1)
assert uf.same(0, 1)
assert uf.size(0) == 2
```

## 共通の約束

- 頂点・添字は0始まり。入力が1始まりなら読み込み時に1を引く。
- 区間は半開区間`[left, right)`。空区間の結果は0や指定した単位元。
- 受け取ったグラフや初期配列は書き換えない。
- 数学関数以外はmodを自動では取らない。必要なら演算で指定する。
- 汎用木の演算は結合的で、値・単位元・作用を破壊的に変更しないこと。
- 添字チェックは`assert`、代表的な前提違反は`ValueError`。入力の完全な検証をする設計ではない。
- 計算量は指定した演算がO(1)の場合。長い文字列の連結などは演算自体のコストも加わる。

## ライブラリ一覧

全85 APIを分野別にまとめています。実装はすべて同じ`mogura/`階層にあり、一覧の「実装」から開けます。

[使用例・設定方法](docs/usage.md) / [頻出処理の選び方](docs/frequent_patterns.md) / **[DP・DFSを問題設定から使う](docs/dp_dfs.md)** / [Python基本操作メモ](docs/python_notes.md)

| 分野 | API | 用途・条件 | 実装 |
|---|---|---|---|
| 基本・区間処理 | `mogura_compress` | 値を小さい順に0からの連番に置き換える（座標圧縮）。元の値の一覧と対応表も返す / O(n log n) | [basic.py](mogura/basic.py) |
| 基本・区間処理 | `mogura_prefix_sum` | 先頭に0を置いた累積和 `S` を作る。区間 `[l, r)` の和は `S[r] - S[l]` / 構築O(n)、取得O(1) | [basic.py](mogura/basic.py) |
| 基本・区間処理 | `mogura_bisect_int` | 単調な条件を満たす最小または最大の整数を二分探索する。真偽が一度だけ切り替わる範囲を指定 | [basic.py](mogura/basic.py) |
| 基本・区間処理 | `MoguraPrefixSum2D` | 2次元累積和で長方形の和を求める。0と1の表なら範囲内の1の個数がわかる。更新不可 / 構築O(HW)、取得O(1) | [range_utils.py](mogura/range_utils.py) |
| 基本・区間処理 | `mogura_subarrays_sum_leq` | 非負配列で、和がK以下の空でない連続区間の個数と最大長を求める（しゃくとり法） / O(n) | [range_utils.py](mogura/range_utils.py) |
| 基本・区間処理 | `mogura_true_runs` | 偶数が続く範囲など、条件を満たす要素が連続する区間をひとまとまりずつ返す / O(n) | [range_utils.py](mogura/range_utils.py) |
| 基本・区間処理 | `MoguraImos` | 複数の区間に加算し、最後に各位置の合計をまとめて求める（いもす法） / 加算O(1)、復元O(n) | [imos.py](mogura/imos.py) |
| 基本・区間処理 | `MoguraImos2D` | 複数の長方形に加算し、最後に各マスの合計を求める。重なりの集計に使える / 加算O(1)、復元O(HW) | [imos.py](mogura/imos.py) |
| 基本・区間処理 | `mogura_subarrays_distinct_leq` | 異なる値がK種類以下の空でない連続区間の個数と最大長を求める。文字列や負数も可 / O(n) | [window.py](mogura/window.py) |
| 基本・区間処理 | `mogura_subarrays_cover` | 指定した全種類を含む空でない連続区間を数える。各種類は1つあればよい / O(n + 指定数) | [window.py](mogura/window.py) |
| 基本・区間処理 | `mogura_count_subarrays_sum` | 和がちょうどKになる空でない連続区間を数える。負数も可 / 期待O(n) | [prefix_count.py](mogura/prefix_count.py) |
| 基本・区間処理 | `mogura_count_subarrays_divisible` | 和がMの倍数になる空でない連続区間を数える。負数も可。Mは正の整数 / 期待O(n) | [prefix_count.py](mogura/prefix_count.py) |
| 基本・区間処理 | `mogura_count_subarrays_sum_between` | 和がL以上R以下の空でない連続区間を数える。負数も可 / O(n log n) | [prefix_count.py](mogura/prefix_count.py) |
| 基本・区間処理 | `mogura_distinct_cover_segments` | ラベル付きの区間を重ね、場所ごとに何種類のラベルがあるかを返す。「開始・終了の地点だけを順番に見て、種類ごとの出現数を増減する」イベント走査。同じラベルが重なっても1種類 / O(q log q) | [sweep.py](mogura/sweep.py) |
| 基本・区間処理 | `mogura_interval_schedule` | 「終了が早い予定から選ぶ」貪欲法で、重ならない予定をできるだけ多く選び、元の添字を返す。終了と次の開始が同時でも可 / O(n log n) | [sweep.py](mogura/sweep.py) |
| データ構造 | `MoguraDSU` | グループを併合し、2点が同じグループかを判定する。代表とサイズの一覧も取得可（Union-Find）。分割不可 / [使い方](docs/usage.md#union-find) | [dsu.py](mogura/dsu.py) |
| データ構造 | `MoguraWeightedDSU` | 「BはAより3大きい」「CはBより2大きい」のような関係を登録し、差を求める（この例ではCはAより5大きい）。「CはAより4大きい」など、以前の関係と矛盾する登録は `False` を返す。`diff(a, b)` はBの値からAの値を引いた差、関係が不明なら `None` | [weighted_dsu.py](mogura/weighted_dsu.py) |
| データ構造 | `MoguraFenwickTree` | 1点加算・区間和・転倒数の集計に使う（BIT）。非負配列なら累積和が初めてK以上になる位置も探せる / 加算・取得・探索O(log n) | [fenwick.py](mogura/fenwick.py) |
| データ構造 | `MoguraSegTree` | 1点に代入・加算する。区間の最小値・最大値・和・最大公約数を `mode` で選べる。単調な条件で右端も探索可 / O(log n) / [使い方](docs/segment_trees.md) | [segtree.py](mogura/segtree.py) |
| データ構造 | `MoguraRangeSegTree` | 1点や区間全体に加算・代入する。区間の和・最小値・最大値を `mode` で選べる（遅延セグメント木） / O(log n) / [使い方](docs/segment_trees.md) | [lazy_segtree.py](mogura/lazy_segtree.py) |
| データ構造 | `MoguraLazySegTree` | 区間の更新と集計を自分で定義する汎用版。例えば各値を `ax + b` に変え、区間和を求める / O(log n) | [lazy_segtree.py](mogura/lazy_segtree.py) |
| データ構造 | `MoguraSortedMultiset` | 重複を許して値を追加・削除し、K番目に小さい値や指定値の前後の値を探す / 更新・順位は償却O(√n)、前後検索O(log n) | [ordered_multiset.py](mogura/ordered_multiset.py) |
| データ構造 | `MoguraSortedSet` | 「値を追加・削除しながら、小さい順で管理する」重複なしの集合。同じ値は1個だけ保持し、K番目や前後の値を探す / 更新は償却O(√n)、前後検索O(log n) / [使い方](docs/frequent_patterns.md#重複を除くならmogurasortedset) | [ordered_set.py](mogura/ordered_set.py) |
| データ構造 | `MoguraIntervalSet` | 整数の区間を追加・削除し、重なりを除いた全体の長さを求める。指定した点を含むかも判定できる | [interval_set.py](mogura/interval_set.py) |
| データ構造 | `MoguraMedian` | 数を追加しながら、中央値と各値から中央値までの距離の総和を求める。偶数個なら中央の小さい方 / 追加O(log n)、取得O(1) | [median.py](mogura/median.py) |
| グラフ・木 | `mogura_bfs` | 重みのないグラフで、最寄りの始点から各頂点までの最小辺数と親を求める。複数始点可 / O(V+E) | [graph.py](mogura/graph.py) |
| グラフ・木 | `mogura_zero_one_bfs` | 辺の重みが0か1のとき、各頂点までの最短距離と親を求める。複数始点可 / O(V+E) | [graph_extra.py](mogura/graph_extra.py) |
| グラフ・木 | `mogura_dijkstra` | 辺の重みがすべて0以上のとき、各頂点までの最短距離と親を求める。複数始点可 | [graph.py](mogura/graph.py) |
| グラフ・木 | `mogura_bellman_ford` | 1つの始点からの最短距離を求める。負の辺も使え、負閉路の影響を受ける頂点は `-inf` / O(VE+V+E) | [graph_extra.py](mogura/graph_extra.py) |
| グラフ・木 | `mogura_floyd_warshall` | すべての頂点間の最短距離を求める。到達不能なら `inf`、負閉路を経由できるなら `-inf` / O(V³) | [graph_extra.py](mogura/graph_extra.py) |
| グラフ・木 | `mogura_restore_path` | BFSなどの親配列から、始点から目的地までの頂点列を復元する。到達可否は先に確認 / O(経路長) | [graph.py](mogura/graph.py) |
| グラフ・木 | `mogura_dfs_orders` | 再帰を使わずに深さ優先探索し、各頂点を訪れる順・探索を終える順・親を返す / O(V+E) | [graph_extra.py](mogura/graph_extra.py) |
| グラフ・木 | `mogura_toposort` | すべての有向辺 `u → v` で `u` が `v` より先に来るよう頂点を並べる。閉路があれば `None` / O(V+E) | [graph.py](mogura/graph.py) |
| グラフ・木 | `mogura_scc` | 有向グラフで「互いに行き来できる頂点を、ひとつのグループにまとめる」強連結成分分解（SCC）。グループの番号はトポロジカル順 / O(V+E) | [graph.py](mogura/graph.py) |
| グラフ・木 | `MoguraLCA` | 無向木で2頂点の最小共通祖先や距離（辺数）、指定した頂点のK個上の祖先を求める / 構築O(n log n)、取得O(log n) | [lca.py](mogura/lca.py) |
| グラフ・木 | `mogura_kruskal` | 無向辺のリストから、各成分を最小コストでつなぐ辺を選ぶ（最小全域森）。総コストと成分数も返す | [mst.py](mogura/mst.py) |
| グラフ・木 | `mogura_prim` | 隣接リストから、各成分を最小コストでつなぐ辺を選ぶ（最小全域森）。無向辺は両方向に登録 | [mst.py](mogura/mst.py) |
| グラフ・木 | `MoguraHopcroftKarp` | 二部グラフで各頂点を1回まで使い、左右のペアをできるだけ多く作る。大規模な入力向け / O((V+E)√V) | [matching.py](mogura/matching.py) |
| グラフ・木 | `MoguraBipartiteMatching` | 二部グラフで頂点が重ならない最大ペア数とペア一覧を求める。辺を追加して再計算可 / O(L×(L+R+E)) | [matching.py](mogura/matching.py) |
| グラフ・木 | `mogura_grid_bfs` | 壁を避けて上下左右に進み、最寄りの始点から各マスへの最短手数を求める。複数始点可 / O(HW) | [graph_patterns.py](mogura/graph_patterns.py) |
| グラフ・木 | `mogura_bipartite` | 無向グラフで隣同士が別の色になるよう2色で塗り分ける。できなければ奇数長の閉路を返す / O(V+E) | [graph_patterns.py](mogura/graph_patterns.py) |
| グラフ・木 | `mogura_dfs_events` | DFSで各頂点に入るときと出るときに頂点と親を返す。経路上の値の追加・取り消しに使える / O(V+E) / [使い方](docs/dp_dfs.md) | [dfs_patterns.py](mogura/dfs_patterns.py) |
| グラフ・木 | `mogura_tree_euler` | 無向木の各部分木が配列の1区間に収まるよう頂点を並べる。部分木の和や一括更新に使える / O(n) / [使い方](docs/dp_dfs.md) | [dfs_patterns.py](mogura/dfs_patterns.py) |
| グラフ・木 | `mogura_functional_graph` | 各頂点の行き先が1つのグラフで、全サイクルと各頂点からサイクルまでの歩数を求める / O(n) / [使い方](docs/frequent_patterns.md#関数グラフのサイクル検出) | [functional_graph.py](mogura/functional_graph.py) |
| グラフ・木 | `MoguraDoubling` | 行き先が各頂点に1つのとき、K回移動後の位置や途中の得点の合計を求める。最大移動回数を指定 / 取得O(log K) | [doubling.py](mogura/doubling.py) |
| 動的計画法 | `mogura_knapsack01` | 各品物を1個まで選び、総重量がW以下での最大価値を求める（0/1ナップサック）。重さは非負整数 / O(NW) / [使い方](docs/dp_dfs.md) | [dp_patterns.py](mogura/dp_patterns.py) |
| 動的計画法 | `mogura_sequence_dp` | 各位置でK通りから1つずつ選んで合計点を最大化する。「前日と同じ行動は禁止」などの条件も指定可 / O(NK²) | [dp_patterns.py](mogura/dp_patterns.py) |
| 動的計画法 | `mogura_digit_dp` | 「各桁の和が3の倍数」などの条件を満たす上限以下の正整数を数える（桁DP）。0を含める設定も可 | [dp_patterns.py](mogura/dp_patterns.py) |
| 動的計画法 | `mogura_lis` | 最長増加部分列の長さと元の添字を求める。`strict=False` なら同じ値が続いてもよい / O(n log n) | [dp.py](mogura/dp.py) |
| 動的計画法 | `mogura_lcs` | 2つの列から順序を保って取り出せる最長の共通部分列とその長さを求める。飛び飛びでも可 / O(nm) | [dp.py](mogura/dp.py) |
| 動的計画法 | `mogura_hamiltonian_cost` | 全頂点を1回ずつ訪れる最小コストを求める。始点の固定や始点に戻る巡回（TSP）も可 / O(n²2ⁿ) | [dp.py](mogura/dp.py) |
| 動的計画法 | `mogura_interval_dp` | 隣り合う区間を順にまとめる最小コストを全区間について求める。結合時の追加コストを指定 / O(n³) | [dp.py](mogura/dp.py) |
| 動的計画法 | `mogura_grid_path_count` | 壁を避けて左上から右下へ、右と下だけで進む経路を数える。`mod=None` で正確な個数を返す / O(HW) | [dp.py](mogura/dp.py) |
| 動的計画法 | `mogura_tree_independent_set` | 無向木で隣り合う頂点を同時に選ばず、重みの合計を最大化する。選んだ頂点も返す / O(n) | [dp.py](mogura/dp.py) |
| 動的計画法 | `mogura_expected_steps` | 歩数と確率から、ゴールに着くか通り過ぎるまでの試行回数の期待値を求める。歩数は正、確率の合計は1 | [dp.py](mogura/dp.py) |
| 数学・数論 | `mogura_sieve` | N以下の素数を小さい順にすべて列挙する / O(N log log N) | [number_theory.py](mogura/number_theory.py) |
| 数学・数論 | `mogura_factorize` | 正整数を素因数分解し、各素因数とその指数を辞書で返す。少数の問い合わせ向け / O(√N) | [number_theory.py](mogura/number_theory.py) |
| 数学・数論 | `MoguraOsaK` | 上限まで前計算し、範囲内の正整数を何度も素因数分解する。指数の辞書か素因数のリストを返す / 1回O(log n) | [math_extra.py](mogura/math_extra.py) |
| 数学・数論 | `mogura_divisors` | 正整数Nの約数を1から小さい順に列挙する / O(√N) | [math_extra.py](mogura/math_extra.py) |
| 数学・数論 | `mogura_extgcd` | 整数aとbの最大公約数gと、`ax + by = g` を満たす整数x、yを求める。負数や0も可 | [number_theory.py](mogura/number_theory.py) |
| 数学・数論 | `MoguraComb` | 組み合わせ数 `nCr` と順列数 `nPr` を素数 `mod` で割った余りを求める。`n ≤ 前計算の上限 < mod` / 取得O(1) | [number_theory.py](mogura/number_theory.py) |
| 数学・数論 | `mogura_ceil_div` | 整数の割り算を小数に変換せずに切り上げる。負数も可。分母は0以外 | [math_extra.py](mogura/math_extra.py) |
| 数学・数論 | `mogura_base_digits` | 非負整数をB進法に変換し、上の桁から順に整数のリストで返す。Bは2以上 | [math_extra.py](mogura/math_extra.py) |
| 数学・数論 | `mogura_team_sizes` | 全チームが1人以上になる人数配分を列挙する。チームを区別するか選べる。個人の割り当ては含まない | [math_extra.py](mogura/math_extra.py) |
| 幾何・行列 | `mogura_angle_sort` | 整数座標の点を角度順に並べる（偏角ソート）。中心・開始方向・回転方向・同角の順を指定可 / O(n log n) / [使い方](docs/angle_sort.md) | [angle_sort.py](mogura/angle_sort.py) |
| 幾何・行列 | `mogura_cross` | ベクトルOAとOBの外積を求める。OからAへ向かうとき、正ならBは左側、負なら右側 | [geometry.py](mogura/geometry.py) |
| 幾何・行列 | `mogura_dot` | ベクトルOAとOBの内積を求める。長さがともに正なら、内積が0かどうかで直交を判定できる | [geometry.py](mogura/geometry.py) |
| 幾何・行列 | `mogura_distance_squared` | 2点間の距離の二乗を求める。平方根を取らずに距離の大小を比較できる | [geometry.py](mogura/geometry.py) |
| 幾何・行列 | `mogura_segments_intersect` | 整数座標の2線分が交わるか判定する。端点での接触・重なり・長さ0の線分も扱える | [geometry.py](mogura/geometry.py) |
| 幾何・行列 | `mogura_rotate_point` | 指定した中心の周りに点を反時計回りに回転し、移動後の座標を返す。角度は度で指定 | [geometry.py](mogura/geometry.py) |
| 幾何・行列 | `mogura_transpose` | 行と列を入れ替えた行列を新しい二重リストで返す。各行の長さをそろえる / O(HW) | [geometry.py](mogura/geometry.py) |
| 幾何・行列 | `mogura_rotate_grid` | グリッドを時計回りに90度ずつ指定回数だけ回す。負の回数なら反時計回り | [geometry.py](mogura/geometry.py) |
| 文字列 | `mogura_z_algorithm` | 文字列の各位置から、先頭と何文字連続で一致するかを求める。配列にも使える / O(n) | [string.py](mogura/string.py) |
| 文字列 | `mogura_z_search` | パターンが現れる開始位置を重なりも含めてすべて返す。`ababa` の `aba` なら `[0, 2]` / O(n+m) | [string.py](mogura/string.py) |
| 文字列 | `mogura_manacher` | 文字を中心とする奇数長の回文と、文字の間を中心とする偶数長の回文の最大半径を各位置で求める / O(n) | [string.py](mogura/string.py) |
| 文字列 | `mogura_run_length` | 同じ値の連続を `(値, 回数)` にまとめる。`aaabb` なら `[('a', 3), ('b', 2)]` / O(n) | [string.py](mogura/string.py) |
| 文字列 | `MoguraTrie` | 文字列を追加し、完全一致・前方一致の件数を調べる。全ペアの共通接頭辞の長さの合計も求められる | [trie.py](mogura/trie.py) |
| 文字列 | `MoguraRollingHash` | 部分文字列を二重ハッシュで比較する。異なる文字列でもハッシュが一致することがある / 構築O(n)、比較O(1) | [rolling_hash.py](mogura/rolling_hash.py) |
| 全探索・探索テンプレート | `mogura_states` | 各位置でB通りから選び、長さNの列をすべて列挙する。Bが2なら「選ぶ・選ばない」の全探索に使える | [enumeration.py](mogura/enumeration.py) |
| 全探索・探索テンプレート | `mogura_distinct_permutations` | 同じ値を含む列の並べ替えを、重複を除いて辞書順に列挙する。要素数が少ない場合に使う | [enumeration.py](mogura/enumeration.py) |
| 全探索・探索テンプレート | `mogura_anneal_simple` | 解のコピーを少しずつ変え、指定回数の焼きなましで見つけた最良の解と得点を返す / [使い方](docs/heuristic_templates.md) | [heuristic_simple.py](mogura/heuristic_simple.py) |
| 全探索・探索テンプレート | `mogura_beam_search_simple` | 各手で得点上位の候補だけを残し、指定手数後の最良の候補と得点を返す（ビームサーチ） | [heuristic_simple.py](mogura/heuristic_simple.py) |
| 全探索・探索テンプレート | `mogura_anneal` | 焼きなましで高得点の解を探す。回数・時間の上限と、候補の作り方・評価・コピー方法を指定できる | [heuristic.py](mogura/heuristic.py) |
| 全探索・探索テンプレート | `mogura_beam_search` | ビームサーチで得点の高い完成解を探す。途中と完成時の評価を分けられ、重複除去や時間制限にも対応 | [heuristic.py](mogura/heuristic.py) |
| 全探索・探索テンプレート | `MoguraInteractiveIO` | 対話問題で質問と最終回答を送信し、自動で `flush` する。手元のテストでは模擬応答に切り替えられる | [interactive.py](mogura/interactive.py) |

詳細な引数・戻り値・計算量・前提は、各クラス/関数のdocstringに記載しています。AtCoder形式の「入力形式・入力例・出力例・読み込みコード」は1アルゴリズムにつき1箇所です。クラスはクラス直下に代表例を置き、各メソッドは操作の説明を記載しています。単独の関数はその関数直下に例を置いています。入力の頂点番号は主に1始まり、配列の添字・半開区間は0始まりと各例に明記しています。これは使用方法を示す例で、ライブラリ自体が標準入力を読むわけではありません。全85箇所の入力例を実際に読み込ませ、出力例との一致を自動検証します。

## 提出用に1ファイルへ展開

各ライブラリ・使用例ファイルの先頭に、公開済みの同じ内容を指す`# Source: ...`コメントを付けています。手動コピーする場合は、このコメントも一緒に提出コードへ残してください。関数だけを抜き出す場合も、元ファイル先頭の参照URLを添えます。複数ファイルを使う場合は、それぞれの参照URLを残します。コメントは追加直前の公開コミットを指しており、参照先との差はURLコメントの追加だけです。今後コードを変更した場合は、新しい版を公開して参照先も更新します。

自分の解答を`main.py`へ書き、必要なモジュールだけ指定します。

```sh
git rev-parse HEAD
python3 tools/bundle.py dsu graph --main main.py --source-ref <公開済みの40桁コミットSHA> --output submission.py
python3 submission.py < input.txt
```

`<公開済みの40桁コミットSHA>`は実際の値へ置き換えてください。展開後は`submission.py`を提出します。ツールはAIを呼ばず、指定したソースの連結とmogura importの除去だけを行います。コードの難読化・圧縮はしません。

対応するimportは、トップレベルの`from mogura.graph import mogura_dijkstra`のような形式です。別名import、`*`、`import mogura.graph`、同じ行に別の文を置いたimportには対応せず、エラーにします。mainで使うモジュールを指定してください。ライブラリ内部の依存（例: mst→dsu）は自動展開します。

`--source-ref`なしでも開発用に出力できますが、未公開の注意コメントが付き、出典URLは付きません。指定時は手元のコードとそのローカルGitコミットの一致を検査し、古いURLで修正版を引用することを防ぎます。GitHubでの公開状況や公開時刻は自動確認しません。Git履歴のないZIP取得ではこの検査が使えないためgit cloneしてください。

公開済みのexamplesファイルを`--main`へ指定した場合は、そのファイルの出典も出力します。自分の解答を任意のファイルへ書いた場合、その解答は自分で記述する前提です。別のAI生成コードを加える場合は別途、事前公開と参照URLが必要です。

## コンテスト前の公開運用

このコードは生成AIの支援で事前作成しています。[AtCoder生成AI対策ルール（2026年10月14日版）](https://info.atcoder.jp/entry/llm-rules-ja)に沿って、コピーして使うコードを開始前にWeb公開し、使用時に参照URLを添付します。

1. 開始前に変更とテストを終え、GitHubへpushする。
2. ログアウト状態でも実際のファイルを読めることを確認する。ローカルのcommitだけでは公開にならない。
3. その公開版のコミットSHAを控え、同じ版のコードを使う。
4. bundleの`--source-ref`にそのSHAを指定し、提出コードにSourceコメントを残す。
5. 開催中のABC/ARC/AGCではAI補完・AIデバッグ等を使用しない。

参照URLのコメント記載とコミット固定URLは、このリポジトリで採用する運用方法です。AtCoderが特定のコメント形式やGitHub利用を要求しているわけではありません。ライブラリの利用判断・問題への適用は自分で行います。ルール変更時には公式告知を確認してください。

## 補足資料

[元ファイルと移行先の対応表](docs/desktop_inventory.md) / [更新履歴](CHANGELOG.md)

## 検証と性能

```sh
python3 -m unittest discover -s tests -v
```

固定シードのランダム入力と境界ケースで検証します。区間処理はPythonリスト、DijkstraはWarshall–Floyd、SCCは到達可能性、LCAは親を辿る方法、文字列は愚直探索と比較します。深さ10000〜20000の鎖状グラフ・木と提出用展開後の実行も確認します。頻出処理は区間の全列挙・整数点の集合・選択の全探索・全塗り分け等の独立な愚直解と比較します。

GitHub ActionsでもCPython 3.9 / 3.13 / PyPy 3.10 / PyPy 3.11-v7.3.20で実行します。AtCoderの過去問へ自動提出はしていません。Pythonの実行時間とメモリは問題の制約に応じて別途見積もってください。特に汎用遅延セグメント木は関数呼び出しとタプル生成が多く、専用実装より定数倍が大きくなります。

## ライセンスと出典

MIT License。コピー・再配布時には著作権表示とライセンス表示を保持してください。bundle出力にはライセンスをコメントとして付けます。

一般的なアルゴリズムをこのリポジトリ用に実装しました。`mogura`の命名は識別用で、アルゴリズムの新規性を意味しません。第三者コードを今後追加する場合は[THIRD_PARTY.md](THIRD_PARTY.md)へ出典と条件を記録します。
