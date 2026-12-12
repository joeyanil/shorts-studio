# Prop catalogue (engines/three3d/engine/assets/props)

Use with `await put('kenney'|'kaykit', '<name>', x, z, ry, {k, y})` inside a film (see engines/three3d/FILM-API.md). Names are the file names without extension. Both kits are CC0 (licences next to the files: LICENSE-Kenney.txt, LICENSE-KayKit). A model's origin can sit at a corner: measure with `window.__dbg` before placing decals.

## Kenney furniture (140)
- **bathroom**: bathroomCabinet, bathroomCabinetDrawer, bathroomMirror, bathroomSink, bathroomSinkSquare, bathtub, shower, showerRound
- **rugs, plants, decor**: bear, dryer, pillow, pillowBlue, pillowBlueLong, pillowLong, plantSmall1, plantSmall2, plantSmall3, pottedPlant, rugDoormat, rugRectangle, rugRound, rugRounded, rugSquare
- **beds**: bedBunk, bedDouble, bedSingle, cabinetBed, cabinetBedDrawer, cabinetBedDrawerTable
- **seating**: bench, benchCushion, benchCushionLow, chair, chairCushion, chairDesk, chairModernCushion, chairModernFrameCushion, chairRounded, loungeChair, loungeChairRelax, loungeDesignChair, loungeDesignSofa, loungeDesignSofaCorner, loungeSofa, loungeSofaCorner, loungeSofaLong, loungeSofaOttoman, stoolBar, stoolBarSquare
- **storage**: bookcaseClosed, bookcaseClosedDoors, bookcaseClosedWide, bookcaseOpen, bookcaseOpenLow, books, cabinetTelevision, cabinetTelevisionDoors, cardboardBoxClosed, cardboardBoxOpen, coatRack, coatRackStanding
- **lights**: ceilingFan, lampRoundFloor, lampRoundTable, lampSquareCeiling, lampSquareFloor, lampSquareTable, lampWall
- **computer & media**: computerKeyboard, computerMouse, computerScreen, laptop, radio
- **tables**: desk, deskCorner, sideTable, sideTableDrawers, table, tableCloth, tableCoffee, tableCoffeeGlass, tableCoffeeGlassSquare, tableCoffeeSquare, tableCross, tableCrossCloth, tableGlass, tableRound
- **floor, walls, doors**: doorway, doorwayFront, doorwayOpen, floorCorner, floorCornerRound, floorFull, floorHalf, hoodLarge, hoodModern, paneling
- **kitchen**: kitchenBar, kitchenBarEnd, kitchenBlender, kitchenCabinet, kitchenCabinetCornerInner, kitchenCabinetCornerRound, kitchenCabinetDrawer, kitchenCabinetUpper, kitchenCabinetUpperCorner, kitchenCabinetUpperDouble, kitchenCabinetUpperLow, kitchenCoffeeMachine, kitchenFridge, kitchenFridgeBuiltIn, kitchenFridgeLarge, kitchenFridgeSmall, kitchenMicrowave, kitchenSink, kitchenStove, kitchenStoveElectric
- **other**: speaker, speakerSmall, stairs, stairsCorner, stairsOpen, stairsOpenSingle, televisionAntenna, televisionModern, televisionVintage, toaster, toilet, toiletSquare, trashcan, wall, wallCorner, wallCornerRond, wallDoorway, wallDoorwayWide, wallHalf, wallWindow, wallWindowSlide, washer, washerDryerStacked

## KayKit furniture bits (53)
- **seating**: armchair, armchair_pillows, chair_A, chair_A_wood, chair_B, chair_B_wood, chair_C, chair_stool, chair_stool_wood, couch, couch_pillows
- **beds**: bed_double_A, bed_double_B, bed_single_A, bed_single_B
- **storage & shelves**: book_set, book_single, cabinet_medium, cabinet_medium_decorated, cabinet_small, cabinet_small_decorated, shelf_A_big, shelf_A_small, shelf_B_large, shelf_B_large_decorated, shelf_B_small, shelf_B_small_decorated
- **plants**: cactus_medium_A, cactus_medium_B, cactus_small_A, cactus_small_B
- **lights**: lamp_standing, lamp_table
- **pictures**: pictureframe_large_A, pictureframe_large_B, pictureframe_medium, pictureframe_small_A, pictureframe_small_B, pictureframe_small_C, pictureframe_standing_A, pictureframe_standing_B
- **rugs & pillows**: pillow_A, pillow_B, rug_oval_A, rug_oval_B, rug_rectangle_A, rug_rectangle_B, rug_rectangle_stripes_A, rug_rectangle_stripes_B
- **tables**: table_low, table_medium, table_medium_long, table_small

## Rigs and textures
- `assets/rigs/Xbot.glb`: the Mixamo Xbot skeleton + animation clips every character uses (idle, walk, run, etc.).
- `assets/props/texture/furniturebits_texture.png`: shared KayKit colour texture.
- Fonts for captions/titles: `engine/film/Anton.ttf`, `Inter-Black.otf`.
