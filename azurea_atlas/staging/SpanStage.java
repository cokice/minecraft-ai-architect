// Offline staging only. Input is the exact delta produced by terrain.plan.
import java.nio.file.*;
import java.util.*;
import java.lang.reflect.Proxy;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.nbt.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.*;
import net.minecraft.world.level.chunk.storage.*;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.util.SimpleBitStorage;

public class SpanStage {
    static final Map<BlockPos,BlockState> changes=new LinkedHashMap<>();
    static final Map<ChunkPos,CompoundTag> chunks=new LinkedHashMap<>();
    static final Map<ChunkPos,Map<Integer,PalettedContainer<BlockState>>> sections=new HashMap<>();
    static final Path dir=Path.of("demo","dimensions","minecraft","overworld","region");
    static int count=0;
    static BlockState get(BlockPos p){
        var map=sections.get(new ChunkPos(p.getX()>>4,p.getZ()>>4));
        if(map==null || !map.containsKey(p.getY()>>4))return Blocks.AIR.defaultBlockState();
        return map.get(p.getY()>>4).get(p.getX()&15,p.getY()&15,p.getZ()&15);
    }
    static RegionFile open(ChunkPos c) throws Exception {
        Path path=dir.resolve("r."+(c.x()>>5)+"."+(c.z()>>5)+".mca");
        if(!Files.isRegularFile(path))throw new IllegalStateException("Missing "+path);
        return new RegionFile(new RegionStorageInfo("demo",Level.OVERWORLD,"chunk"),path,dir,true);
    }
    static void check(boolean ok,String what) {
        if(!ok)throw new IllegalStateException(what);
    }
    public static void main(String[] args) throws Exception {
        SharedConstants.tryDetectVersion();
        Bootstrap.bootStrap();
        var reg=RegistryAccess.fromRegistryOfRegistries(BuiltInRegistries.REGISTRY);
        try(var packs=new net.minecraft.server.packs.resources.MultiPackResourceManager(
            net.minecraft.server.packs.PackType.SERVER_DATA,
            List.of(net.minecraft.server.packs.repository.ServerPacksSource.createVanillaPackSource()))){
            for(var tags:net.minecraft.tags.TagLoader.loadTagsForExistingRegistries(packs,reg))tags.apply();
        }
        var ops=NbtOps.INSTANCE;
        var codec=PalettedContainer.codecRW(BlockState.CODEC,Strategy.createForBlockStates(Block.BLOCK_STATE_REGISTRY),Blocks.AIR.defaultBlockState());
        var diff=NbtIo.readCompressed(Path.of("delta.nbt"), NbtAccounter.unlimitedHeap());
        var palette=new ArrayList<BlockState>();
        for(var t:diff.getListOrEmpty("palette")) {
            palette.add(BlockState.CODEC.parse(ops,t).getOrThrow());
        }
        for(var t:diff.getListOrEmpty("blocks")){
            var data=(CompoundTag)t;
            var p=data.getListOrEmpty("pos");
            var pos=new BlockPos(p.getInt(0).orElseThrow(),p.getInt(1).orElseThrow(),p.getInt(2).orElseThrow());
            var ck=new ChunkPos(pos.getX()>>4,pos.getZ()>>4);
            if(!chunks.containsKey(ck)){
                try(var f=open(ck);var in=f.getChunkDataInputStream(ck)){
                    var root=NbtIo.read(in);
                    check(root.getIntOr("xPos",0)==ck.x()&&root.getIntOr("zPos",0)==ck.z()&&root.getIntOr("DataVersion",0)==4903&&root.getStringOr("Status","").equals("minecraft:full"),"Chunk mismatch");
                    chunks.put(ck,root);
                    var sectionsHere=new HashMap<Integer,PalettedContainer<BlockState>>();
                    for(var s:root.getListOrEmpty("sections")){
                        var sec=(CompoundTag)s;
                        if(sec.contains("block_states"))sectionsHere.put(sec.getIntOr("Y",999),codec.parse(ops,sec.get("block_states")).getOrThrow());
                    }
                    check(sectionsHere.size()==24,"Section count "+ck);
                    sections.put(ck,sectionsHere);
                }
            }
            var state=palette.get(data.getIntOr("state",-1));
            check(!get(pos).hasBlockEntity() && (!state.isAir() || get(pos).is(Blocks.SPRUCE_FENCE) && pos.getX()==-542 && pos.getY()==64 && Math.abs(pos.getZ()-322)<=1),"Unexpected edit at "+pos);
            changes.put(pos,state);
            sections.get(ck).get(pos.getY()>>4).getAndSet(pos.getX()&15,pos.getY()&15,pos.getZ()&15,state);
            if(state.hasBlockEntity()){
                BlockEntity entity=((EntityBlock)state.getBlock()).newBlockEntity(pos,state);
                var nbt=entity.saveWithFullMetadata(reg);
                check(BlockEntity.loadStatic(pos,state,nbt,reg)!=null,"Failed to load entity "+pos);
                var list=chunks.get(ck).getListOrEmpty("block_entities");
                list.add(nbt);
                chunks.get(ck).put("block_entities",list);
                count++;
            }
        }
        LevelReader view=(LevelReader)Proxy.newProxyInstance(SpanStage.class.getClassLoader(),new Class[]{LevelReader.class},(o,m,a)->switch(m.getName()){
            case "getBlockState" -> get((BlockPos)a[0]);
            case "getFluidState" -> get((BlockPos)a[0]).getFluidState();
            case "getMaxLocalRawBrightness","getRawBrightness","getBrightness" -> 15;
            case "getMinY" -> -64;
            case "getHeight" -> 384;
            case "getMaxY" -> 319;
            case "isClientSide" -> false;
            case "isEmptyBlock" -> get((BlockPos)a[0]).isAir();
            default -> throw new UnsupportedOperationException(m.getName());
        });
        for(var e:changes.entrySet()){
            var state=e.getValue();var p=e.getKey();
            check(state.canSurvive(view,p),"CHECK SUPPORT "+p+" "+state+" on "+get(p.below()));
        }
        for(var e:chunks.entrySet()){
            var ck=e.getKey();var root=e.getValue();
            var here=sections.get(ck);
            for(var s:root.getListOrEmpty("sections")){
                var sec=(CompoundTag)s;
                int y=sec.getIntOr("Y",999);
                if(y>=2 && y<=5)sec.put("block_states",codec.encodeStart(ops,here.get(y)).getOrThrow());
                sec.remove("BlockLight");
                sec.remove("SkyLight");
            }
            root.remove("isLightOn");
            var maps=root.getCompoundOrEmpty("Heightmaps");
            for(String key:List.of("WORLD_SURFACE","MOTION_BLOCKING","MOTION_BLOCKING_NO_LEAVES","OCEAN_FLOOR")){
                var opaque=Heightmap.Types.valueOf(key).isOpaque();
                var values=new SimpleBitStorage(9,256);
                for(int i=0;i<256;i++){
                    int y=319;
                    while(y>=-64&&!opaque.test(here.get(y>>4).get(i&15,y&15,i>>4)))y--;
                    values.set(i,y+65);
                }
                maps.putLongArray(key,values.getRaw());
            }
            try(var f=open(ck)){
                try(var out=f.getChunkDataOutputStream(ck)){NbtIo.write(root,out);}
                f.flush();
            }
            try(var f=open(ck);var in=f.getChunkDataInputStream(ck)){
                var checkRoot=NbtIo.read(in);
                check(checkRoot.equals(root),"Region roundtrip error");
                for(var s:checkRoot.getListOrEmpty("sections")){
                    var sec=(CompoundTag)s;
                    if(sec.contains("block_states"))here.put(sec.getIntOr("Y",999),codec.parse(ops,sec.get("block_states")).getOrThrow());
                }
            }
        }
        changes.forEach((p,state)->check(get(p)==state,"Roundtrip mismatch at "+p));
        System.out.println("VANILLA_ROUNDTRIP_OK blocks="+changes.size()+" chunks="+chunks.size()+" block_entities="+count);
    }
}
