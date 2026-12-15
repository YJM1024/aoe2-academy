"""Read raw cell masks and object sightings at the same physical sample."""
import struct
import duckdb
from reference import table, require


def check_views(path, seat, frames, conflicts, previous):
    entities, world, fog = (table(path, name) for name in ("entities", "world", "fow"))
    end = frames[-1]["at_ms"]
    rows = duckdb.sql(f'''
        WITH source AS (
          SELECT id, ownerId, masterId, worldX, worldY, lastSeen[{seat+1}] seen,
                 "sage:windowId" w, "sage:creationTime" born
          FROM {entities}
          WHERE "sage:modelType"='CombatEntity' AND NOT doppleFlag AND ownerId IN (1,2)
              AND insideObjId=0 AND "sage:ductType" IN ('Created','Updated')
              AND "sage:deletionTime" IS NULL AND len(lastSeen)=3
              AND worldX>=0 AND worldX<120 AND worldY>=0 AND worldY<120
        ), joined AS (
          SELECT e.*, t.time ms, m.visibilityMask mask
          FROM source e JOIN {world} t ON t."sage:windowId"=e.w
          JOIN {fog} m ON t.time=m.time AND m.x=floor(e.worldX)::INT AND m.y=floor(e.worldY)::INT
          WHERE t.time<={end} AND (born IS NULL OR born<=t.time)
        )
        SELECT id,ownerId,masterId,worldX,worldY,seen,w,ms,min(mask),max(mask)
        FROM joined GROUP BY ALL ORDER BY ms,id''').fetchall()
    def bits(x, y):
        return struct.pack("<ff", x, y)

    memory, rejected, index = {}, set(), 0
    for frame in frames:
        target = frame["at_ms"]
        while index < len(rows) and rows[index][7] <= target:
            obj, owner, master, x, y, seen, w, ms, low, high = rows[index]
            index += 1
            mask = low == high and low is not None and bool(low & (1 << seat))
            if mask and seen == ms:
                memory[obj] = (owner, master, bits(x,y), ms, w)
            if ms == end and obj in conflicts and mask != (seen == ms):
                rejected.add(obj)
        actual = frame["entities"]
        require([e["id"] for e in actual] == sorted(memory), "projection membership")
        for e in actual:
            require((e["owner_id"], e["master_id"], bits(e["x"],e["y"]), e["last_seen_ms"],
                     e["seen_window"]) == memory[e["id"]], "last verified observation")
            require(e["remembered"] == (e["last_seen_ms"] != target) and
                    e["model"] == "CombatEntity" and e["generation"] == 1, "visibility state")
    require(rejected == conflicts and all(memory[obj][3] == previous for obj in conflicts),
            "missing conflict evidence")
