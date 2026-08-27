                 START GAME
                     │
                     ▼
              MapData.load()
                     │
        ┌────────────┼─────────────┐
        ▼            ▼             ▼
     heights       slope      terrain_cost
        │
        ▼
     base.png
        │
        ▼
   TerrainRenderer


              GAMEPLAY
                  │
       ┌──────────┴──────────┐
       ▼                     ▼
   Territory             Expansion
       │                     │
       │              ┌──────┴──────┐
       │              │             │
       │           Dijkstra      frontline
       │              │             │
       └──────────────┴─────────────┘
                      │
                      ▼
             TerritoryRenderer
                 │          │
                 ▼          ▼
             territory   frontline
              overlay     overlay