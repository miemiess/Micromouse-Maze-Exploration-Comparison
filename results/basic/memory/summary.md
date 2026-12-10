## 未知地图探索

| 地图组 | 算法 | 成功率 | 平均步数 | 步数/最短路（均值） | 中位数 | 最大 | 平均转向 | 平均重复访问 | 计算 ms（中位数） | 扩展节点 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| backtracker_loop0 | dfs | 10/10 | 102.8 | 1.188 | 1.0 | 1.7547 | 67.5 | 12.9 | 0.271 |  |
| backtracker_loop0 | flood_fill | 10/10 | 77 | 1.0 | 1.0 | 1.0 | 50.5 | 0 | 60.398 |  |
| backtracker_loop0 | greedy_dfs | 10/10 | 94.2 | 1.125 | 1.036 | 1.6918 | 62.5 | 8.6 | 0.967 |  |
| backtracker_loop0 | prior_astar | 10/10 | 77 | 1.0 | 1.0 | 1.0 | 50.5 | 0 | 16.868 |  |
| backtracker_loop0 | prior_astar_fixed | 10/10 | 77 | 1.0 | 1.0 | 1.0 | 50.5 | 0 | 15.008 |  |
| backtracker_loop0 | prior_astar_no_penalty | 10/10 | 77 | 1.0 | 1.0 | 1.0 | 50.5 | 0 | 5.931 |  |
| backtracker_loop0 | prior_astar_no_post | 10/10 | 77 | 1.0 | 1.0 | 1.0 | 50.5 | 0 | 15.919 |  |
| backtracker_loop0 | random_walk | 5/10 | 1555.6 | 33.142 | 40.625 | 47.9756 | 2133.6 | 1501.4 | 6.172 |  |
| backtracker_loop0 | repeated_astar | 10/10 | 77 | 1.0 | 1.0 | 1.0 | 50.5 | 0 | 4.729 |  |
| backtracker_loop0 | wall_follower_left | 10/10 | 116.2 | 1.466 | 1.26 | 2.439 | 78.9 | 19.6 | 0.488 |  |
| backtracker_loop0 | wall_follower_right | 10/10 | 134.6 | 1.566 | 1.079 | 4.4483 | 94.3 | 28.8 | 0.367 |  |
| backtracker_loop10 | dfs | 10/10 | 93.8 | 5.131 | 2.382 | 19.8125 | 64.6 | 20.9 | 0.182 |  |
| backtracker_loop10 | flood_fill | 10/10 | 32.3 | 1.703 | 1.257 | 4.5625 | 22.1 | 1.7 | 20.011 |  |
| backtracker_loop10 | greedy_dfs | 10/10 | 40.7 | 2.12 | 1.692 | 4.6875 | 27.3 | 5.8 | 0.455 |  |
| backtracker_loop10 | prior_astar | 10/10 | 25.8 | 1.298 | 1.177 | 2.04 | 18.3 | 1.3 | 4.42 |  |
| backtracker_loop10 | prior_astar_fixed | 10/10 | 25.8 | 1.298 | 1.177 | 2.04 | 18.3 | 1.3 | 4.216 |  |
| backtracker_loop10 | prior_astar_no_penalty | 10/10 | 27.5 | 1.412 | 1.177 | 2.9375 | 18.9 | 0.7 | 1.54 |  |
| backtracker_loop10 | prior_astar_no_post | 10/10 | 25.8 | 1.298 | 1.177 | 2.04 | 18.3 | 1.3 | 3.99 |  |
| backtracker_loop10 | random_walk | 10/10 | 1127.5 | 58.13 | 30.44 | 236.5 | 1475.7 | 1043.3 | 0.853 |  |
| backtracker_loop10 | repeated_astar | 10/10 | 27.5 | 1.412 | 1.177 | 2.9375 | 18.9 | 0.7 | 1.115 |  |
| backtracker_loop10 | wall_follower_left | 3/10 | 87.667 | 5.068 | 1.833 | 11.6875 | 50.667 | 14.333 | 0.698 |  |
| backtracker_loop10 | wall_follower_right | 3/10 | 111.667 | 5.351 | 7.053 | 7.125 | 73 | 15.667 | 0.635 |  |
| backtracker_loop30 | dfs | 10/10 | 165.4 | 10.264 | 9.783 | 17.8571 | 109.6 | 35.1 | 0.431 |  |
| backtracker_loop30 | flood_fill | 10/10 | 20.9 | 1.351 | 1.355 | 1.8571 | 10.8 | 0.7 | 15.91 |  |
| backtracker_loop30 | greedy_dfs | 10/10 | 25.2 | 1.619 | 1.355 | 4.1875 | 13.7 | 0.8 | 0.241 |  |
| backtracker_loop30 | prior_astar | 10/10 | 21.1 | 1.348 | 1.333 | 1.8 | 13.3 | 0.6 | 2.948 |  |
| backtracker_loop30 | prior_astar_fixed | 10/10 | 20.9 | 1.334 | 1.333 | 1.6667 | 13.4 | 0.9 | 2.984 |  |
| backtracker_loop30 | prior_astar_no_penalty | 10/10 | 21.1 | 1.348 | 1.333 | 1.8 | 13.3 | 0.6 | 1.097 |  |
| backtracker_loop30 | prior_astar_no_post | 10/10 | 21.1 | 1.348 | 1.333 | 1.8 | 13.3 | 0.6 | 2.947 |  |
| backtracker_loop30 | random_walk | 10/10 | 455.8 | 29.231 | 28.071 | 52.0667 | 553.6 | 380.4 | 0.539 |  |
| backtracker_loop30 | repeated_astar | 10/10 | 21.1 | 1.348 | 1.333 | 1.8 | 13.3 | 0.6 | 0.791 |  |
| backtracker_loop30 | wall_follower_left | 0/10 |  |  |  |  |  |  | 0.381 |  |
| backtracker_loop30 | wall_follower_right | 0/10 |  |  |  |  |  |  | 0.402 |  |
| external | dfs | 394/394 | 248.812 | 5.065 | 4.5 | 35.0 | 139.581 | 80.794 | 0.585 |  |
| external | flood_fill | 394/394 | 120.838 | 2.31 | 1.903 | 29.7143 | 65.553 | 21.244 | 61.59 |  |
| external | greedy_dfs | 394/394 | 165.52 | 3.232 | 2.505 | 35.0 | 93.914 | 43.518 | 1.248 |  |
| external | prior_astar | 394/394 | 130.645 | 2.397 | 2.16 | 19.4211 | 76.036 | 33.98 | 16.629 |  |
| external | prior_astar_fixed | 394/394 | 130.485 | 2.399 | 2.174 | 19.4211 | 75.797 | 33.741 | 16.794 |  |
| external | prior_astar_no_penalty | 394/394 | 113.997 | 2.168 | 1.769 | 28.1429 | 64.277 | 19.53 | 5.368 |  |
| external | prior_astar_no_post | 394/394 | 130.645 | 2.397 | 2.16 | 19.4211 | 76.036 | 33.98 | 15.668 |  |
| external | random_walk | 197/394 | 2348.827 | 53.487 | 44.296 | 273.0 | 2769.036 | 2207.883 | 4.386 |  |
| external | repeated_astar | 394/394 | 114.048 | 2.169 | 1.774 | 28.1429 | 64.272 | 19.513 | 4.101 |  |
| external | wall_follower_left | 89/394 | 135.404 | 2.888 | 1.717 | 33.5714 | 83.067 | 26.438 | 0.31 |  |
| external | wall_follower_right | 89/394 | 148.494 | 2.677 | 1.814 | 16.4783 | 96.787 | 31.404 | 0.332 |  |
| kruskal_loop0 | dfs | 10/10 | 162.2 | 10.279 | 6.01 | 27.8571 | 138.7 | 71 | 0.403 |  |
| kruskal_loop0 | flood_fill | 10/10 | 29.7 | 1.567 | 1.414 | 3.16 | 21.3 | 6 | 16.559 |  |
| kruskal_loop0 | greedy_dfs | 10/10 | 35.1 | 1.82 | 1.414 | 3.56 | 24.9 | 8.6 | 0.247 |  |
| kruskal_loop0 | prior_astar | 10/10 | 32.3 | 1.703 | 1.5 | 3.32 | 25.7 | 8.2 | 4.882 |  |
| kruskal_loop0 | prior_astar_fixed | 10/10 | 32.3 | 1.703 | 1.5 | 3.32 | 25.7 | 8.2 | 4.931 |  |
| kruskal_loop0 | prior_astar_no_penalty | 10/10 | 32.1 | 1.699 | 1.586 | 3.08 | 25.3 | 7.8 | 1.704 |  |
| kruskal_loop0 | prior_astar_no_post | 10/10 | 32.3 | 1.703 | 1.5 | 3.32 | 25.7 | 8.2 | 4.498 |  |
| kruskal_loop0 | random_walk | 9/10 | 857.444 | 50.96 | 25.571 | 230.1765 | 1125.889 | 807.222 | 0.63 |  |
| kruskal_loop0 | repeated_astar | 10/10 | 32.1 | 1.699 | 1.586 | 3.08 | 25.3 | 7.8 | 1.229 |  |
| kruskal_loop0 | wall_follower_left | 10/10 | 254.3 | 15.646 | 17.187 | 27.2857 | 221.7 | 116.1 | 1.115 |  |
| kruskal_loop0 | wall_follower_right | 10/10 | 100.7 | 5.563 | 4.139 | 10.8095 | 89.1 | 41.4 | 0.247 |  |
| kruskal_loop10 | dfs | 10/10 | 133.8 | 8.626 | 9.875 | 18.0625 | 112.3 | 41.2 | 0.506 |  |
| kruskal_loop10 | flood_fill | 10/10 | 24.1 | 1.488 | 1.393 | 2.4286 | 13.8 | 2.5 | 15.848 |  |
| kruskal_loop10 | greedy_dfs | 10/10 | 26.1 | 1.599 | 1.5 | 2.75 | 15.4 | 2.8 | 0.247 |  |
| kruskal_loop10 | prior_astar | 10/10 | 25.4 | 1.577 | 1.5 | 2.8571 | 19.1 | 4.3 | 4.874 |  |
| kruskal_loop10 | prior_astar_fixed | 10/10 | 25.4 | 1.577 | 1.5 | 2.8571 | 19.1 | 4.3 | 4.476 |  |
| kruskal_loop10 | prior_astar_no_penalty | 10/10 | 25.2 | 1.563 | 1.5 | 2.7143 | 18.4 | 3.8 | 1.646 |  |
| kruskal_loop10 | prior_astar_no_post | 10/10 | 25.4 | 1.577 | 1.5 | 2.8571 | 19.1 | 4.3 | 4.817 |  |
| kruskal_loop10 | random_walk | 10/10 | 742.7 | 45.497 | 35.504 | 133.5 | 951.9 | 683.7 | 0.815 |  |
| kruskal_loop10 | repeated_astar | 10/10 | 25.2 | 1.563 | 1.5 | 2.7143 | 18.4 | 3.8 | 1.183 |  |
| kruskal_loop10 | wall_follower_left | 2/10 | 215 | 14.021 | 14.021 | 15.5714 | 191 | 66 | 0.96 |  |
| kruskal_loop10 | wall_follower_right | 2/10 | 84.5 | 5.336 | 5.336 | 6.5294 | 71.5 | 31 | 1.037 |  |
| kruskal_loop30 | dfs | 10/10 | 166.5 | 11.348 | 11.658 | 19.875 | 128.9 | 47.8 | 0.476 |  |
| kruskal_loop30 | flood_fill | 10/10 | 20.4 | 1.409 | 1.232 | 2.2667 | 10.8 | 1.9 | 14.733 |  |
| kruskal_loop30 | greedy_dfs | 10/10 | 19.7 | 1.362 | 1.232 | 1.9286 | 10.2 | 1.6 | 0.225 |  |
| kruskal_loop30 | prior_astar | 10/10 | 19.4 | 1.335 | 1.25 | 2.0 | 12.3 | 2 | 2.952 |  |
| kruskal_loop30 | prior_astar_fixed | 10/10 | 19.4 | 1.335 | 1.25 | 2.0 | 12.3 | 2 | 3.329 |  |
| kruskal_loop30 | prior_astar_no_penalty | 10/10 | 19.4 | 1.335 | 1.25 | 2.0 | 12.3 | 2 | 1.067 |  |
| kruskal_loop30 | prior_astar_no_post | 10/10 | 19.4 | 1.335 | 1.25 | 2.0 | 12.3 | 2 | 2.811 |  |
| kruskal_loop30 | random_walk | 10/10 | 399.2 | 27.049 | 9.607 | 90.3125 | 476.5 | 334.8 | 0.204 |  |
| kruskal_loop30 | repeated_astar | 10/10 | 19.4 | 1.335 | 1.25 | 2.0 | 12.3 | 2 | 0.766 |  |
| kruskal_loop30 | wall_follower_left | 0/10 |  |  |  |  |  |  | 0.557 |  |
| kruskal_loop30 | wall_follower_right | 0/10 |  |  |  |  |  |  | 0.562 |  |
| prim_loop0 | dfs | 10/10 | 181.7 | 11.87 | 13.424 | 15.5556 | 148.4 | 82.9 | 0.636 |  |
| prim_loop0 | flood_fill | 10/10 | 79.4 | 5.178 | 5.533 | 9.1429 | 52.7 | 32 | 69.505 |  |
| prim_loop0 | greedy_dfs | 10/10 | 148 | 9.612 | 9.744 | 24.0 | 116.7 | 66.3 | 1.824 |  |
| prim_loop0 | prior_astar | 10/10 | 71.6 | 4.664 | 4.756 | 8.4286 | 52.1 | 28.5 | 8.661 |  |
| prim_loop0 | prior_astar_fixed | 10/10 | 72 | 4.687 | 4.783 | 8.4286 | 52.3 | 28.9 | 8.909 |  |
| prim_loop0 | prior_astar_no_penalty | 10/10 | 88.2 | 5.751 | 6.382 | 8.8571 | 65.3 | 37 | 6.114 |  |
| prim_loop0 | prior_astar_no_post | 10/10 | 71.6 | 4.664 | 4.756 | 8.4286 | 52.1 | 28.5 | 7.726 |  |
| prim_loop0 | random_walk | 9/10 | 1720.444 | 118.012 | 92.867 | 338.6429 | 2232.667 | 1638.778 | 1.907 |  |
| prim_loop0 | repeated_astar | 10/10 | 88.2 | 5.751 | 6.382 | 8.8571 | 65.3 | 37 | 3.608 |  |
| prim_loop0 | wall_follower_left | 10/10 | 209.3 | 13.732 | 13.491 | 18.0714 | 177.5 | 96.7 | 0.777 |  |
| prim_loop0 | wall_follower_right | 10/10 | 230.2 | 15.204 | 15.321 | 17.9375 | 191.7 | 107.3 | 0.861 |  |
| prim_loop10 | dfs | 10/10 | 172.2 | 11.81 | 11.549 | 20.7333 | 137.8 | 64.4 | 0.514 |  |
| prim_loop10 | flood_fill | 10/10 | 47.9 | 3.257 | 2.938 | 7.8 | 29 | 13.5 | 32.16 |  |
| prim_loop10 | greedy_dfs | 10/10 | 80.7 | 5.531 | 2.929 | 18.4286 | 58.7 | 27.6 | 0.502 |  |
| prim_loop10 | prior_astar | 10/10 | 57.1 | 3.9 | 3.533 | 7.1429 | 40.7 | 17.9 | 6.779 |  |
| prim_loop10 | prior_astar_fixed | 10/10 | 57.1 | 3.909 | 3.691 | 7.1429 | 40.7 | 18.4 | 8.216 |  |
| prim_loop10 | prior_astar_no_penalty | 10/10 | 57.8 | 3.952 | 3.4 | 7.5333 | 41 | 17.7 | 2.917 |  |
| prim_loop10 | prior_astar_no_post | 10/10 | 57.1 | 3.9 | 3.533 | 7.1429 | 40.7 | 17.9 | 5.53 |  |
| prim_loop10 | random_walk | 10/10 | 2128.5 | 144.966 | 143.124 | 277.0625 | 2690.1 | 1992.9 | 2.734 |  |
| prim_loop10 | repeated_astar | 10/10 | 57.8 | 3.952 | 3.4 | 7.5333 | 41 | 17.7 | 1.97 |  |
| prim_loop10 | wall_follower_left | 6/10 | 149.5 | 10.429 | 10.607 | 13.1429 | 126.167 | 52.5 | 0.708 |  |
| prim_loop10 | wall_follower_right | 6/10 | 141.333 | 9.833 | 9.621 | 12.4667 | 110.667 | 47 | 0.577 |  |
| prim_loop30 | dfs | 10/10 | 132.5 | 9.425 | 10.679 | 14.5714 | 98.7 | 30.7 | 0.428 |  |
| prim_loop30 | flood_fill | 10/10 | 26.5 | 1.863 | 1.607 | 2.7333 | 13.4 | 3.7 | 17.681 |  |
| prim_loop30 | greedy_dfs | 10/10 | 51 | 3.564 | 2.0 | 11.0714 | 32.2 | 13.4 | 0.333 |  |
| prim_loop30 | prior_astar | 10/10 | 25.8 | 1.819 | 1.624 | 3.3571 | 14.2 | 3.8 | 2.101 |  |
| prim_loop30 | prior_astar_fixed | 10/10 | 25.6 | 1.805 | 1.643 | 2.9286 | 14.4 | 3.9 | 2.974 |  |
| prim_loop30 | prior_astar_no_penalty | 10/10 | 25 | 1.761 | 1.624 | 2.6429 | 14 | 2.8 | 1.058 |  |
| prim_loop30 | prior_astar_no_post | 10/10 | 25.8 | 1.819 | 1.624 | 3.3571 | 14.2 | 3.8 | 2.332 |  |
| prim_loop30 | random_walk | 10/10 | 538.7 | 38.0 | 39.714 | 57.4 | 631.6 | 455.6 | 0.71 |  |
| prim_loop30 | repeated_astar | 10/10 | 25 | 1.761 | 1.624 | 2.6429 | 14 | 2.8 | 0.904 |  |
| prim_loop30 | wall_follower_left | 2/10 | 73.5 | 5.11 | 5.11 | 6.2857 | 56.5 | 13.5 | 0.465 |  |
| prim_loop30 | wall_follower_right | 2/10 | 95.5 | 6.576 | 6.576 | 6.8667 | 58.5 | 16 | 0.473 |  |
| wilson_loop0 | dfs | 10/10 | 144.3 | 6.063 | 5.829 | 12.8182 | 118.1 | 59.6 | 0.435 |  |
| wilson_loop0 | flood_fill | 10/10 | 92 | 4.621 | 2.127 | 14.8571 | 68.2 | 33.7 | 69.544 |  |
| wilson_loop0 | greedy_dfs | 10/10 | 164.9 | 7.764 | 6.292 | 24.7857 | 130.9 | 69.2 | 1.487 |  |
| wilson_loop0 | prior_astar | 10/10 | 68.2 | 2.856 | 1.905 | 5.4167 | 53.8 | 24.3 | 11.969 |  |
| wilson_loop0 | prior_astar_fixed | 10/10 | 68.2 | 2.856 | 1.905 | 5.4167 | 53.8 | 24.3 | 11.259 |  |
| wilson_loop0 | prior_astar_no_penalty | 10/10 | 66 | 2.935 | 1.762 | 8.9091 | 50.8 | 21.6 | 3.522 |  |
| wilson_loop0 | prior_astar_no_post | 10/10 | 68.2 | 2.856 | 1.905 | 5.4167 | 53.8 | 24.3 | 10.93 |  |
| wilson_loop0 | random_walk | 9/10 | 1192.889 | 48.489 | 41.167 | 113.1429 | 1558.889 | 1122.556 | 1.797 |  |
| wilson_loop0 | repeated_astar | 10/10 | 66 | 2.935 | 1.762 | 8.9091 | 50.8 | 21.6 | 3.391 |  |
| wilson_loop0 | wall_follower_left | 10/10 | 149.1 | 6.282 | 5.453 | 13.3333 | 126.5 | 62 | 0.55 |  |
| wilson_loop0 | wall_follower_right | 10/10 | 217.2 | 11.067 | 8.851 | 22.0667 | 183.7 | 95.3 | 0.816 |  |
| wilson_loop10 | dfs | 10/10 | 221.5 | 12.638 | 13.026 | 25.4286 | 175.7 | 76.5 | 0.734 |  |
| wilson_loop10 | flood_fill | 10/10 | 42.8 | 2.373 | 2.011 | 4.3571 | 29.3 | 7.4 | 28.692 |  |
| wilson_loop10 | greedy_dfs | 10/10 | 51.5 | 2.838 | 1.821 | 8.6667 | 35.7 | 11.5 | 0.396 |  |
| wilson_loop10 | prior_astar | 10/10 | 35.4 | 1.845 | 1.804 | 3.1053 | 25.6 | 7 | 4.95 |  |
| wilson_loop10 | prior_astar_fixed | 10/10 | 35.4 | 1.845 | 1.804 | 3.1053 | 25.6 | 7 | 5.197 |  |
| wilson_loop10 | prior_astar_no_penalty | 10/10 | 38.3 | 2.035 | 1.771 | 3.3571 | 28.3 | 7.5 | 2.136 |  |
| wilson_loop10 | prior_astar_no_post | 10/10 | 35.4 | 1.845 | 1.804 | 3.1053 | 25.6 | 7 | 4.629 |  |
| wilson_loop10 | random_walk | 10/10 | 1257.4 | 68.136 | 67.951 | 124.4444 | 1595.7 | 1161.3 | 1.664 |  |
| wilson_loop10 | repeated_astar | 10/10 | 38.3 | 2.035 | 1.771 | 3.3571 | 28.3 | 7.5 | 1.486 |  |
| wilson_loop10 | wall_follower_left | 2/10 | 144 | 4.287 | 4.287 | 6.6842 | 112.5 | 44 | 0.92 |  |
| wilson_loop10 | wall_follower_right | 2/10 | 158 | 7.842 | 7.842 | 14.0 | 127.5 | 48 | 1.056 |  |
| wilson_loop30 | dfs | 10/10 | 204.6 | 14.432 | 14.929 | 17.4286 | 147 | 49.9 | 0.564 |  |
| wilson_loop30 | flood_fill | 10/10 | 21.7 | 1.535 | 1.464 | 2.8571 | 10.2 | 1.3 | 16.096 |  |
| wilson_loop30 | greedy_dfs | 10/10 | 22.4 | 1.585 | 1.464 | 2.8571 | 10.4 | 1.3 | 0.246 |  |
| wilson_loop30 | prior_astar | 10/10 | 19.7 | 1.386 | 1.414 | 1.5714 | 10.8 | 1.1 | 2.905 |  |
| wilson_loop30 | prior_astar_fixed | 10/10 | 20.3 | 1.429 | 1.429 | 1.7143 | 11.6 | 1.6 | 2.994 |  |
| wilson_loop30 | prior_astar_no_penalty | 10/10 | 19.7 | 1.386 | 1.414 | 1.5714 | 10.8 | 1.1 | 0.934 |  |
| wilson_loop30 | prior_astar_no_post | 10/10 | 19.7 | 1.386 | 1.414 | 1.5714 | 10.8 | 1.1 | 2.322 |  |
| wilson_loop30 | random_walk | 10/10 | 533.1 | 37.832 | 24.955 | 149.5714 | 641.5 | 451.8 | 0.509 |  |
| wilson_loop30 | repeated_astar | 10/10 | 19.7 | 1.386 | 1.414 | 1.5714 | 10.8 | 1.1 | 0.77 |  |
| wilson_loop30 | wall_follower_left | 0/10 |  |  |  |  |  |  | 0.49 |  |
| wilson_loop30 | wall_follower_right | 0/10 |  |  |  |  |  |  | 0.48 |  |
| ALL | dfs | 514/514 | 227.325 | 6.082 | 4.918 | 35.0 | 135.152 | 73.467 | 0.55 |  |
| ALL | flood_fill | 514/514 | 102.64 | 2.303 | 1.843 | 29.7143 | 56.71 | 18.315 | 53.282 |  |
| ALL | greedy_dfs | 514/514 | 141.654 | 3.266 | 2.272 | 35.0 | 82.467 | 37.589 | 1.055 |  |
| ALL | prior_astar | 514/514 | 109.459 | 2.318 | 2.019 | 19.4211 | 64.829 | 27.973 | 13.889 |  |
| ALL | prior_astar_fixed | 514/514 | 109.348 | 2.321 | 2.008 | 19.4211 | 64.671 | 27.825 | 13.785 |  |
| ALL | prior_astar_no_penalty | 514/514 | 97.058 | 2.171 | 1.713 | 28.1429 | 56.058 | 16.967 | 4.559 |  |
| ALL | prior_astar_no_post | 514/514 | 109.459 | 2.318 | 2.019 | 19.4211 | 64.829 | 27.973 | 12.87 |  |
| ALL | random_walk | 309/514 | 1864.929 | 55.496 | 42.735 | 338.6429 | 2234.922 | 1746.327 | 3.844 |  |
| ALL | repeated_astar | 514/514 | 97.097 | 2.172 | 1.714 | 28.1429 | 56.054 | 16.953 | 3.388 |  |
| ALL | wall_follower_left | 144/514 | 148.368 | 5.229 | 2.197 | 33.5714 | 104.639 | 40.986 | 0.358 |  |
| ALL | wall_follower_right | 144/514 | 152.097 | 4.769 | 2.505 | 22.0667 | 108.333 | 41.958 | 0.374 |  |

峰值内存（tracemalloc 单独运行一轮，整局 Python 对象峰值，含环境记录的轨迹；KiB）：

| 地图组 | 算法 | 中位数 | 最大 |
| --- | --- | --- | --- |
| backtracker_loop0 | dfs | 213.2 | 444.1 |
| backtracker_loop0 | flood_fill | 251.8 | 373.6 |
| backtracker_loop0 | greedy_dfs | 213.7 | 428.7 |
| backtracker_loop0 | prior_astar | 211.4 | 397.3 |
| backtracker_loop0 | prior_astar_fixed | 205.6 | 387.6 |
| backtracker_loop0 | prior_astar_no_penalty | 197.8 | 350.6 |
| backtracker_loop0 | prior_astar_no_post | 211.4 | 397.3 |
| backtracker_loop0 | random_walk | 497.9 | 562.5 |
| backtracker_loop0 | repeated_astar | 173.9 | 305.9 |
| backtracker_loop0 | wall_follower_left | 234.4 | 401.8 |
| backtracker_loop0 | wall_follower_right | 202.3 | 436.0 |
| backtracker_loop10 | dfs | 134.6 | 356.9 |
| backtracker_loop10 | flood_fill | 135.3 | 214.6 |
| backtracker_loop10 | greedy_dfs | 74.3 | 175.5 |
| backtracker_loop10 | prior_astar | 75.2 | 129.2 |
| backtracker_loop10 | prior_astar_fixed | 75.1 | 126.1 |
| backtracker_loop10 | prior_astar_no_penalty | 70.9 | 115.1 |
| backtracker_loop10 | prior_astar_no_post | 75.0 | 127.9 |
| backtracker_loop10 | random_walk | 120.6 | 521.7 |
| backtracker_loop10 | repeated_astar | 61.0 | 97.3 |
| backtracker_loop10 | wall_follower_left | 277.6 | 320.0 |
| backtracker_loop10 | wall_follower_right | 266.6 | 320.0 |
| backtracker_loop30 | dfs | 250.9 | 437.2 |
| backtracker_loop30 | flood_fill | 118.5 | 136.1 |
| backtracker_loop30 | greedy_dfs | 52.4 | 138.9 |
| backtracker_loop30 | prior_astar | 65.0 | 84.3 |
| backtracker_loop30 | prior_astar_fixed | 68.2 | 86.2 |
| backtracker_loop30 | prior_astar_no_penalty | 56.7 | 77.9 |
| backtracker_loop30 | prior_astar_no_post | 64.8 | 84.3 |
| backtracker_loop30 | random_walk | 125.8 | 181.1 |
| backtracker_loop30 | repeated_astar | 45.1 | 65.0 |
| backtracker_loop30 | wall_follower_left | 180.9 | 220.7 |
| backtracker_loop30 | wall_follower_right | 180.9 | 220.7 |
| external | dfs | 362.0 | 471.2 |
| external | flood_fill | 269.3 | 451.4 |
| external | greedy_dfs | 259.3 | 471.2 |
| external | prior_astar | 260.4 | 462.3 |
| external | prior_astar_fixed | 260.6 | 460.9 |
| external | prior_astar_no_penalty | 218.6 | 454.8 |
| external | prior_astar_no_post | 258.6 | 461.8 |
| external | random_walk | 564.5 | 692.1 |
| external | repeated_astar | 183.7 | 396.0 |
| external | wall_follower_left | 215.1 | 477.7 |
| external | wall_follower_right | 217.7 | 441.1 |
| kruskal_loop0 | dfs | 179.8 | 404.1 |
| kruskal_loop0 | flood_fill | 119.9 | 172.4 |
| kruskal_loop0 | greedy_dfs | 53.5 | 121.4 |
| kruskal_loop0 | prior_astar | 78.1 | 152.5 |
| kruskal_loop0 | prior_astar_fixed | 77.6 | 150.4 |
| kruskal_loop0 | prior_astar_no_penalty | 62.9 | 122.2 |
| kruskal_loop0 | prior_astar_no_post | 77.3 | 151.4 |
| kruskal_loop0 | random_walk | 81.1 | 598.0 |
| kruskal_loop0 | repeated_astar | 52.0 | 109.4 |
| kruskal_loop0 | wall_follower_left | 317.7 | 420.8 |
| kruskal_loop0 | wall_follower_right | 85.5 | 246.5 |
| kruskal_loop10 | dfs | 258.6 | 359.5 |
| kruskal_loop10 | flood_fill | 116.9 | 140.6 |
| kruskal_loop10 | greedy_dfs | 54.6 | 97.3 |
| kruskal_loop10 | prior_astar | 75.1 | 100.1 |
| kruskal_loop10 | prior_astar_fixed | 74.8 | 100.7 |
| kruskal_loop10 | prior_astar_no_penalty | 60.2 | 82.9 |
| kruskal_loop10 | prior_astar_no_post | 72.0 | 100.3 |
| kruskal_loop10 | random_walk | 110.1 | 271.2 |
| kruskal_loop10 | repeated_astar | 48.4 | 65.5 |
| kruskal_loop10 | wall_follower_left | 333.3 | 393.7 |
| kruskal_loop10 | wall_follower_right | 333.3 | 374.3 |
| kruskal_loop30 | dfs | 250.9 | 368.7 |
| kruskal_loop30 | flood_fill | 108.7 | 133.6 |
| kruskal_loop30 | greedy_dfs | 41.0 | 61.3 |
| kruskal_loop30 | prior_astar | 68.1 | 79.2 |
| kruskal_loop30 | prior_astar_fixed | 71.2 | 82.1 |
| kruskal_loop30 | prior_astar_no_penalty | 48.0 | 64.1 |
| kruskal_loop30 | prior_astar_no_post | 67.8 | 75.6 |
| kruskal_loop30 | random_walk | 49.8 | 285.2 |
| kruskal_loop30 | repeated_astar | 35.6 | 52.4 |
| kruskal_loop30 | wall_follower_left | 227.0 | 258.7 |
| kruskal_loop30 | wall_follower_right | 227.0 | 258.7 |
| prim_loop0 | dfs | 221.8 | 317.3 |
| prim_loop0 | flood_fill | 174.0 | 224.1 |
| prim_loop0 | greedy_dfs | 202.4 | 353.6 |
| prim_loop0 | prior_astar | 117.8 | 193.5 |
| prim_loop0 | prior_astar_fixed | 117.4 | 194.9 |
| prim_loop0 | prior_astar_no_penalty | 128.2 | 185.7 |
| prim_loop0 | prior_astar_no_post | 116.7 | 190.1 |
| prim_loop0 | random_walk | 236.8 | 610.2 |
| prim_loop0 | repeated_astar | 105.8 | 152.0 |
| prim_loop0 | wall_follower_left | 224.0 | 320.6 |
| prim_loop0 | wall_follower_right | 237.7 | 289.4 |
| prim_loop10 | dfs | 221.3 | 360.0 |
| prim_loop10 | flood_fill | 139.3 | 213.9 |
| prim_loop10 | greedy_dfs | 79.7 | 324.3 |
| prim_loop10 | prior_astar | 99.3 | 167.3 |
| prim_loop10 | prior_astar_fixed | 110.8 | 168.1 |
| prim_loop10 | prior_astar_no_penalty | 85.7 | 157.3 |
| prim_loop10 | prior_astar_no_post | 98.4 | 164.6 |
| prim_loop10 | random_walk | 339.6 | 578.5 |
| prim_loop10 | repeated_astar | 69.3 | 122.9 |
| prim_loop10 | wall_follower_left | 230.8 | 347.6 |
| prim_loop10 | wall_follower_right | 223.1 | 347.6 |
| prim_loop30 | dfs | 230.8 | 274.7 |
| prim_loop30 | flood_fill | 117.2 | 132.1 |
| prim_loop30 | greedy_dfs | 59.3 | 214.9 |
| prim_loop30 | prior_astar | 60.9 | 105.4 |
| prim_loop30 | prior_astar_fixed | 67.0 | 97.6 |
| prim_loop30 | prior_astar_no_penalty | 56.7 | 73.5 |
| prim_loop30 | prior_astar_no_post | 59.7 | 105.5 |
| prim_loop30 | random_walk | 92.1 | 270.9 |
| prim_loop30 | repeated_astar | 44.6 | 62.5 |
| prim_loop30 | wall_follower_left | 196.9 | 245.9 |
| prim_loop30 | wall_follower_right | 196.9 | 245.9 |
| wilson_loop0 | dfs | 174.5 | 370.9 |
| wilson_loop0 | flood_fill | 188.1 | 306.9 |
| wilson_loop0 | greedy_dfs | 208.7 | 393.6 |
| wilson_loop0 | prior_astar | 130.3 | 294.8 |
| wilson_loop0 | prior_astar_fixed | 126.2 | 288.2 |
| wilson_loop0 | prior_astar_no_penalty | 87.9 | 298.0 |
| wilson_loop0 | prior_astar_no_post | 130.0 | 292.4 |
| wilson_loop0 | random_walk | 201.0 | 576.1 |
| wilson_loop0 | repeated_astar | 74.6 | 261.4 |
| wilson_loop0 | wall_follower_left | 179.7 | 400.0 |
| wilson_loop0 | wall_follower_right | 253.7 | 366.0 |
| wilson_loop10 | dfs | 317.0 | 370.0 |
| wilson_loop10 | flood_fill | 140.2 | 181.2 |
| wilson_loop10 | greedy_dfs | 72.9 | 220.0 |
| wilson_loop10 | prior_astar | 85.9 | 156.8 |
| wilson_loop10 | prior_astar_fixed | 87.0 | 156.0 |
| wilson_loop10 | prior_astar_no_penalty | 83.4 | 124.9 |
| wilson_loop10 | prior_astar_no_post | 83.7 | 156.8 |
| wilson_loop10 | random_walk | 215.2 | 355.5 |
| wilson_loop10 | repeated_astar | 68.5 | 105.9 |
| wilson_loop10 | wall_follower_left | 316.7 | 386.7 |
| wilson_loop10 | wall_follower_right | 316.7 | 386.7 |
| wilson_loop30 | dfs | 294.4 | 332.2 |
| wilson_loop30 | flood_fill | 115.1 | 139.8 |
| wilson_loop30 | greedy_dfs | 49.1 | 81.3 |
| wilson_loop30 | prior_astar | 66.6 | 72.1 |
| wilson_loop30 | prior_astar_fixed | 68.8 | 73.0 |
| wilson_loop30 | prior_astar_no_penalty | 51.8 | 64.7 |
| wilson_loop30 | prior_astar_no_post | 64.2 | 68.9 |
| wilson_loop30 | random_walk | 80.9 | 394.2 |
| wilson_loop30 | repeated_astar | 40.3 | 48.6 |
| wilson_loop30 | wall_follower_left | 204.3 | 234.7 |
| wilson_loop30 | wall_follower_right | 204.3 | 234.7 |
| ALL | dfs | 327.7 | 471.2 |
| ALL | flood_fill | 250.1 | 451.4 |
| ALL | greedy_dfs | 235.6 | 471.2 |
| ALL | prior_astar | 228.8 | 462.3 |
| ALL | prior_astar_fixed | 229.0 | 460.9 |
| ALL | prior_astar_no_penalty | 191.1 | 454.8 |
| ALL | prior_astar_no_post | 226.3 | 461.8 |
| ALL | random_walk | 505.9 | 692.1 |
| ALL | repeated_astar | 159.8 | 396.0 |
| ALL | wall_follower_left | 217.6 | 477.7 |
| ALL | wall_follower_right | 219.0 | 441.1 |

## 已知地图规划（参照）

| 地图组 | 算法 | 成功率 | 平均步数 | 步数/最短路（均值） | 中位数 | 最大 | 平均转向 | 平均重复访问 | 计算 ms（中位数） | 扩展节点 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| backtracker_loop0 | astar | 10/10 | 77 | 1.0 | 1.0 | 1.0 | 50.5 | 0 | 0.858 | 99.2 |
| backtracker_loop0 | bfs | 10/10 | 77 | 1.0 | 1.0 | 1.0 | 50.5 | 0 | 0.626 | 106.9 |
| backtracker_loop10 | astar | 10/10 | 19.7 | 1.0 | 1.0 | 1.0 | 13 | 0 | 0.278 | 36.6 |
| backtracker_loop10 | bfs | 10/10 | 19.7 | 1.0 | 1.0 | 1.0 | 12.8 | 0 | 0.305 | 72.1 |
| backtracker_loop30 | astar | 10/10 | 15.6 | 1.0 | 1.0 | 1.0 | 9.4 | 0 | 0.217 | 31 |
| backtracker_loop30 | bfs | 10/10 | 15.6 | 1.0 | 1.0 | 1.0 | 9 | 0 | 0.334 | 85.1 |
| external | astar | 394/394 | 58.495 | 1.0 | 1.0 | 1.0 | 28.949 | 0 | 1.007 | 197.018 |
| external | bfs | 394/394 | 58.495 | 1.0 | 1.0 | 1.0 | 28.221 | 0 | 0.663 | 220.107 |
| kruskal_loop0 | astar | 10/10 | 17.9 | 1.0 | 1.0 | 1.0 | 10.5 | 0 | 0.27 | 33 |
| kruskal_loop0 | bfs | 10/10 | 17.9 | 1.0 | 1.0 | 1.0 | 10.5 | 0 | 0.258 | 58.2 |
| kruskal_loop10 | astar | 10/10 | 16.3 | 1.0 | 1.0 | 1.0 | 9.7 | 0 | 0.246 | 28.6 |
| kruskal_loop10 | bfs | 10/10 | 16.3 | 1.0 | 1.0 | 1.0 | 9.5 | 0 | 0.292 | 67 |
| kruskal_loop30 | astar | 10/10 | 14.5 | 1.0 | 1.0 | 1.0 | 6.3 | 0 | 0.206 | 21.5 |
| kruskal_loop30 | bfs | 10/10 | 14.5 | 1.0 | 1.0 | 1.0 | 6.3 | 0 | 0.333 | 76.9 |
| prim_loop0 | astar | 10/10 | 15.2 | 1.0 | 1.0 | 1.0 | 7.3 | 0 | 0.349 | 41.9 |
| prim_loop0 | bfs | 10/10 | 15.2 | 1.0 | 1.0 | 1.0 | 7.3 | 0 | 0.405 | 94.8 |
| prim_loop10 | astar | 10/10 | 14.5 | 1.0 | 1.0 | 1.0 | 6.9 | 0 | 0.31 | 35.6 |
| prim_loop10 | bfs | 10/10 | 14.5 | 1.0 | 1.0 | 1.0 | 6.9 | 0 | 0.369 | 92.3 |
| prim_loop30 | astar | 10/10 | 14.2 | 1.0 | 1.0 | 1.0 | 6.4 | 0 | 0.244 | 31.4 |
| prim_loop30 | bfs | 10/10 | 14.2 | 1.0 | 1.0 | 1.0 | 6.4 | 0 | 0.4 | 99.5 |
| wilson_loop0 | astar | 10/10 | 23.6 | 1.0 | 1.0 | 1.0 | 12.8 | 0 | 0.308 | 54.1 |
| wilson_loop0 | bfs | 10/10 | 23.6 | 1.0 | 1.0 | 1.0 | 12.8 | 0 | 0.278 | 80.2 |
| wilson_loop10 | astar | 10/10 | 19.4 | 1.0 | 1.0 | 1.0 | 11.1 | 0 | 0.281 | 43.7 |
| wilson_loop10 | bfs | 10/10 | 19.4 | 1.0 | 1.0 | 1.0 | 11.1 | 0 | 0.3 | 86.5 |
| wilson_loop30 | astar | 10/10 | 14.2 | 1.0 | 1.0 | 1.0 | 5.9 | 0 | 0.196 | 23.8 |
| wilson_loop30 | bfs | 10/10 | 14.2 | 1.0 | 1.0 | 1.0 | 5.9 | 0 | 0.359 | 84 |
| ALL | astar | 514/514 | 49.938 | 1.0 | 1.0 | 1.0 | 25.105 | 0 | 0.899 | 160.368 |
| ALL | bfs | 514/514 | 49.938 | 1.0 | 1.0 | 1.0 | 24.531 | 0 | 0.632 | 188.243 |

峰值内存（tracemalloc 单独运行一轮，整局 Python 对象峰值，含环境记录的轨迹；KiB）：

| 地图组 | 算法 | 中位数 | 最大 |
| --- | --- | --- | --- |
| backtracker_loop0 | astar | 166.9 | 229.7 |
| backtracker_loop0 | bfs | 169.9 | 236.7 |
| backtracker_loop10 | astar | 113.7 | 134.5 |
| backtracker_loop10 | bfs | 134.0 | 166.3 |
| backtracker_loop30 | astar | 142.1 | 174.4 |
| backtracker_loop30 | bfs | 176.5 | 211.1 |
| external | astar | 212.0 | 269.4 |
| external | bfs | 222.9 | 267.0 |
| kruskal_loop0 | astar | 108.1 | 130.7 |
| kruskal_loop0 | bfs | 124.8 | 135.4 |
| kruskal_loop10 | astar | 110.5 | 119.9 |
| kruskal_loop10 | bfs | 131.2 | 144.1 |
| kruskal_loop30 | astar | 140.6 | 146.6 |
| kruskal_loop30 | bfs | 175.9 | 180.0 |
| prim_loop0 | astar | 114.2 | 127.4 |
| prim_loop0 | bfs | 146.1 | 164.1 |
| prim_loop10 | astar | 112.4 | 125.2 |
| prim_loop10 | bfs | 146.8 | 161.0 |
| prim_loop30 | astar | 143.5 | 158.4 |
| prim_loop30 | bfs | 186.4 | 196.3 |
| wilson_loop0 | astar | 115.5 | 174.2 |
| wilson_loop0 | bfs | 128.2 | 195.0 |
| wilson_loop10 | astar | 111.7 | 150.0 |
| wilson_loop10 | bfs | 136.8 | 187.9 |
| wilson_loop30 | astar | 140.4 | 154.4 |
| wilson_loop30 | bfs | 179.2 | 189.2 |
| ALL | astar | 200.4 | 269.4 |
| ALL | bfs | 217.2 | 267.0 |
