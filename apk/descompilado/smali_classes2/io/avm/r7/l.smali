.class public final Lio/avm/r7/l;
.super Landroid/graphics/drawable/Drawable;
.source "SourceFile"


# instance fields
.field public final a:[Landroid/graphics/Path;

.field public final b:[F

.field public final c:[Landroid/graphics/Paint$Cap;

.field public final d:[Landroid/graphics/Paint$Join;

.field public final e:Landroid/graphics/Paint;


# direct methods
.method public constructor <init>(II)V
    .locals 21

    move-object/from16 v0, p0

    move/from16 v1, p1

    const/4 v2, 0x2

    const/4 v3, 0x0

    .line 1
    invoke-direct/range {p0 .. p0}, Landroid/graphics/drawable/Drawable;-><init>()V

    new-instance v4, Landroid/graphics/Paint;

    const/4 v5, 0x1

    invoke-direct {v4, v5}, Landroid/graphics/Paint;-><init>(I)V

    iput-object v4, v0, Lio/avm/r7/l;->e:Landroid/graphics/Paint;

    move/from16 v6, p2

    invoke-virtual {v4, v6}, Landroid/graphics/Paint;->setColor(I)V

    if-eq v1, v5, :cond_4

    const/high16 v4, 0x41600000    # 14.0f

    const/high16 v6, 0x40000000    # 2.0f

    const/high16 v7, 0x41400000    # 12.0f

    const/high16 v8, 0x40c00000    # 6.0f

    const/high16 v9, 0x41a00000    # 20.0f

    const/high16 v10, 0x41900000    # 18.0f

    const/high16 v11, 0x40800000    # 4.0f

    if-eq v1, v2, :cond_3

    const/4 v2, 0x3

    const/high16 v12, 0x41200000    # 10.0f

    if-eq v1, v2, :cond_2

    const/4 v2, 0x4

    if-eq v1, v2, :cond_1

    const/4 v2, 0x5

    if-ne v1, v2, :cond_0

    new-array v1, v5, [Landroid/graphics/Path;

    iput-object v1, v0, Lio/avm/r7/l;->a:[Landroid/graphics/Path;

    new-instance v2, Landroid/graphics/Path;

    invoke-direct {v2}, Landroid/graphics/Path;-><init>()V

    invoke-virtual {v2, v8, v8}, Landroid/graphics/Path;->moveTo(FF)V

    invoke-virtual {v2, v10, v10}, Landroid/graphics/Path;->lineTo(FF)V

    invoke-virtual {v2, v10, v8}, Landroid/graphics/Path;->moveTo(FF)V

    invoke-virtual {v2, v8, v10}, Landroid/graphics/Path;->lineTo(FF)V

    aput-object v2, v1, v3

    new-array v1, v5, [F

    aput v6, v1, v3

    iput-object v1, v0, Lio/avm/r7/l;->b:[F

    new-array v1, v5, [Landroid/graphics/Paint$Cap;

    sget-object v2, Landroid/graphics/Paint$Cap;->ROUND:Landroid/graphics/Paint$Cap;

    aput-object v2, v1, v3

    iput-object v1, v0, Lio/avm/r7/l;->c:[Landroid/graphics/Paint$Cap;

    new-array v1, v5, [Landroid/graphics/Paint$Join;

    sget-object v2, Landroid/graphics/Paint$Join;->MITER:Landroid/graphics/Paint$Join;

    aput-object v2, v1, v3

    iput-object v1, v0, Lio/avm/r7/l;->d:[Landroid/graphics/Paint$Join;

    goto/16 :goto_0

    :cond_0
    new-instance v1, Ljava/lang/IllegalArgumentException;

    const/16 v2, 0x1e

    invoke-static {v2}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    invoke-direct {v1, v2}, Ljava/lang/IllegalArgumentException;-><init>(Ljava/lang/String;)V

    throw v1

    :cond_1
    new-array v1, v5, [Landroid/graphics/Path;

    iput-object v1, v0, Lio/avm/r7/l;->a:[Landroid/graphics/Path;

    new-instance v2, Landroid/graphics/Path;

    invoke-direct {v2}, Landroid/graphics/Path;-><init>()V

    invoke-virtual {v2, v9, v7}, Landroid/graphics/Path;->moveTo(FF)V

    invoke-virtual {v2, v11, v7}, Landroid/graphics/Path;->lineTo(FF)V

    invoke-virtual {v2, v12, v8}, Landroid/graphics/Path;->moveTo(FF)V

    invoke-virtual {v2, v11, v7}, Landroid/graphics/Path;->lineTo(FF)V

    invoke-virtual {v2, v12, v10}, Landroid/graphics/Path;->lineTo(FF)V

    aput-object v2, v1, v3

    new-array v1, v5, [F

    aput v6, v1, v3

    iput-object v1, v0, Lio/avm/r7/l;->b:[F

    new-array v1, v5, [Landroid/graphics/Paint$Cap;

    sget-object v2, Landroid/graphics/Paint$Cap;->ROUND:Landroid/graphics/Paint$Cap;

    aput-object v2, v1, v3

    iput-object v1, v0, Lio/avm/r7/l;->c:[Landroid/graphics/Paint$Cap;

    new-array v1, v5, [Landroid/graphics/Paint$Join;

    sget-object v2, Landroid/graphics/Paint$Join;->ROUND:Landroid/graphics/Paint$Join;

    aput-object v2, v1, v3

    iput-object v1, v0, Lio/avm/r7/l;->d:[Landroid/graphics/Paint$Join;

    goto/16 :goto_0

    :cond_2
    new-array v1, v5, [Landroid/graphics/Path;

    iput-object v1, v0, Lio/avm/r7/l;->a:[Landroid/graphics/Path;

    new-instance v2, Landroid/graphics/Path;

    invoke-direct {v2}, Landroid/graphics/Path;-><init>()V

    invoke-virtual {v2, v12, v11}, Landroid/graphics/Path;->moveTo(FF)V

    invoke-virtual {v2, v8, v11}, Landroid/graphics/Path;->lineTo(FF)V

    const/high16 v18, 0x40800000    # 4.0f

    const/high16 v19, 0x40c00000    # 6.0f

    const v14, 0x409ca75f

    const/high16 v15, 0x40800000    # 4.0f

    const/high16 v16, 0x40800000    # 4.0f

    const v17, 0x409ca75f

    move-object v13, v2

    invoke-virtual/range {v13 .. v19}, Landroid/graphics/Path;->cubicTo(FFFFFF)V

    invoke-virtual {v2, v11, v10}, Landroid/graphics/Path;->lineTo(FF)V

    const/high16 v18, 0x40c00000    # 6.0f

    const/high16 v19, 0x41a00000    # 20.0f

    const/high16 v14, 0x40800000    # 4.0f

    const v15, 0x4198d628

    const v16, 0x409ca75f

    const/high16 v17, 0x41a00000    # 20.0f

    invoke-virtual/range {v13 .. v19}, Landroid/graphics/Path;->cubicTo(FFFFFF)V

    invoke-virtual {v2, v10, v9}, Landroid/graphics/Path;->lineTo(FF)V

    const/high16 v18, 0x41a00000    # 20.0f

    const/high16 v19, 0x41900000    # 18.0f

    const v14, 0x4198d628

    const/high16 v15, 0x41a00000    # 20.0f

    const/high16 v16, 0x41a00000    # 20.0f

    const v17, 0x4198d628

    invoke-virtual/range {v13 .. v19}, Landroid/graphics/Path;->cubicTo(FFFFFF)V

    invoke-virtual {v2, v9, v4}, Landroid/graphics/Path;->lineTo(FF)V

    invoke-virtual {v2, v4, v11}, Landroid/graphics/Path;->moveTo(FF)V

    invoke-virtual {v2, v9, v11}, Landroid/graphics/Path;->lineTo(FF)V

    invoke-virtual {v2, v9, v12}, Landroid/graphics/Path;->lineTo(FF)V

    invoke-virtual {v2, v9, v11}, Landroid/graphics/Path;->moveTo(FF)V

    const/high16 v4, 0x41300000    # 11.0f

    const/high16 v7, 0x41500000    # 13.0f

    invoke-virtual {v2, v4, v7}, Landroid/graphics/Path;->lineTo(FF)V

    aput-object v2, v1, v3

    new-array v1, v5, [F

    aput v6, v1, v3

    iput-object v1, v0, Lio/avm/r7/l;->b:[F

    new-array v1, v5, [Landroid/graphics/Paint$Cap;

    sget-object v2, Landroid/graphics/Paint$Cap;->ROUND:Landroid/graphics/Paint$Cap;

    aput-object v2, v1, v3

    iput-object v1, v0, Lio/avm/r7/l;->c:[Landroid/graphics/Paint$Cap;

    new-array v1, v5, [Landroid/graphics/Paint$Join;

    sget-object v2, Landroid/graphics/Paint$Join;->ROUND:Landroid/graphics/Paint$Join;

    aput-object v2, v1, v3

    iput-object v1, v0, Lio/avm/r7/l;->d:[Landroid/graphics/Paint$Join;

    goto/16 :goto_0

    :cond_3
    new-array v1, v5, [Landroid/graphics/Path;

    iput-object v1, v0, Lio/avm/r7/l;->a:[Landroid/graphics/Path;

    new-instance v2, Landroid/graphics/Path;

    invoke-direct {v2}, Landroid/graphics/Path;-><init>()V

    invoke-virtual {v2, v11, v7}, Landroid/graphics/Path;->moveTo(FF)V

    invoke-virtual {v2, v9, v7}, Landroid/graphics/Path;->lineTo(FF)V

    invoke-virtual {v2, v4, v8}, Landroid/graphics/Path;->moveTo(FF)V

    invoke-virtual {v2, v9, v7}, Landroid/graphics/Path;->lineTo(FF)V

    invoke-virtual {v2, v4, v10}, Landroid/graphics/Path;->lineTo(FF)V

    aput-object v2, v1, v3

    new-array v1, v5, [F

    aput v6, v1, v3

    iput-object v1, v0, Lio/avm/r7/l;->b:[F

    new-array v1, v5, [Landroid/graphics/Paint$Cap;

    sget-object v2, Landroid/graphics/Paint$Cap;->ROUND:Landroid/graphics/Paint$Cap;

    aput-object v2, v1, v3

    iput-object v1, v0, Lio/avm/r7/l;->c:[Landroid/graphics/Paint$Cap;

    new-array v1, v5, [Landroid/graphics/Paint$Join;

    sget-object v2, Landroid/graphics/Paint$Join;->ROUND:Landroid/graphics/Paint$Join;

    aput-object v2, v1, v3

    iput-object v1, v0, Lio/avm/r7/l;->d:[Landroid/graphics/Paint$Join;

    goto/16 :goto_0

    :cond_4
    new-array v1, v2, [Landroid/graphics/Path;

    iput-object v1, v0, Lio/avm/r7/l;->a:[Landroid/graphics/Path;

    new-instance v4, Landroid/graphics/Path;

    invoke-direct {v4}, Landroid/graphics/Path;-><init>()V

    const v13, 0x40afd70a    # 5.495f

    invoke-virtual {v4, v13, v13}, Landroid/graphics/Path;->moveTo(FF)V

    const v11, 0x41639c3d

    const v12, 0x4044b884    # 3.073762f

    const v7, 0x40f8ea01

    const v8, 0x404d8a09    # 3.21155f

    const v9, 0x41317992

    const v10, 0x4012b9e9

    move-object v6, v4

    invoke-virtual/range {v6 .. v12}, Landroid/graphics/Path;->cubicTo(FFFFFF)V

    const v11, 0x41a6624e    # 20.798f

    const v12, 0x4114f5c3    # 9.31f

    const v7, 0x418adf73

    const v8, 0x4076b71c

    const v9, 0x419ed41c

    const v10, 0x40c71924

    invoke-virtual/range {v6 .. v12}, Landroid/graphics/Path;->cubicTo(FFFFFF)V

    const/high16 v6, 0x41b80000    # 23.0f

    const v7, 0x4109999a    # 8.6f

    invoke-virtual {v4, v6, v7}, Landroid/graphics/Path;->lineTo(FF)V

    const v6, 0x41a4cccd    # 20.6f

    const v7, 0x41633333    # 14.2f

    invoke-virtual {v4, v6, v7}, Landroid/graphics/Path;->lineTo(FF)V

    const v6, 0x4181999a    # 16.2f

    const/high16 v7, 0x41280000    # 10.5f

    invoke-virtual {v4, v6, v7}, Landroid/graphics/Path;->lineTo(FF)V

    const v6, 0x418f6e98    # 17.929f

    const v7, 0x4122fdf4    # 10.187f

    invoke-virtual {v4, v6, v7}, Landroid/graphics/Path;->lineTo(FF)V

    const v11, 0x4157ff0f

    const v12, 0x40bf7eb5

    const v7, 0x418a572a

    const v8, 0x4101b14e

    const v9, 0x4179c8a9

    const v10, 0x40d05758

    move-object v6, v4

    invoke-virtual/range {v6 .. v12}, Landroid/graphics/Path;->cubicTo(FFFFFF)V

    const v11, 0x40f3b646    # 7.616f

    const v12, 0x40f3b646    # 7.616f

    const v7, 0x41363575

    const v8, 0x40aea611

    const v9, 0x41127a92

    const v10, 0x40c27798

    invoke-virtual/range {v6 .. v12}, Landroid/graphics/Path;->cubicTo(FFFFFF)V

    invoke-virtual {v4, v13, v13}, Landroid/graphics/Path;->lineTo(FF)V

    invoke-virtual {v4}, Landroid/graphics/Path;->close()V

    aput-object v4, v1, v3

    new-instance v4, Landroid/graphics/Path;

    invoke-direct {v4}, Landroid/graphics/Path;-><init>()V

    const v6, 0x41940a3d    # 18.505f

    invoke-virtual {v4, v6, v6}, Landroid/graphics/Path;->moveTo(FF)V

    const v19, 0x411c63c3

    const v20, 0x41a768ef

    const v15, 0x4181c580

    const v16, 0x41a64ebf

    const v17, 0x414e866e

    const v18, 0x41ada8c3

    move-object v14, v4

    invoke-virtual/range {v14 .. v20}, Landroid/graphics/Path;->cubicTo(FFFFFF)V

    const v19, 0x404ced91    # 3.202f

    const v20, 0x416b0a3d    # 14.69f

    const v15, 0x40d48232

    const v16, 0x41a1291d

    const v17, 0x4084af90

    const v18, 0x418e39b7

    invoke-virtual/range {v14 .. v20}, Landroid/graphics/Path;->cubicTo(FFFFFF)V

    const/high16 v7, 0x3f800000    # 1.0f

    const v8, 0x41766666    # 15.4f

    invoke-virtual {v4, v7, v8}, Landroid/graphics/Path;->lineTo(FF)V

    const v7, 0x4059999a    # 3.4f

    const v8, 0x411ccccd    # 9.8f

    invoke-virtual {v4, v7, v8}, Landroid/graphics/Path;->lineTo(FF)V

    const v7, 0x40f9999a    # 7.8f

    const/high16 v8, 0x41580000    # 13.5f

    invoke-virtual {v4, v7, v8}, Landroid/graphics/Path;->lineTo(FF)V

    const v7, 0x40c245a2    # 6.071f

    const v8, 0x415d020c    # 13.813f

    invoke-virtual {v4, v7, v8}, Landroid/graphics/Path;->lineTo(FF)V

    const v19, 0x412800f1

    const v20, 0x41902053

    const v15, 0x40d6a359

    const v16, 0x417e4eb2

    const v17, 0x41063757

    const v18, 0x418bea2a

    invoke-virtual/range {v14 .. v20}, Landroid/graphics/Path;->cubicTo(FFFFFF)V

    const v19, 0x4183126f    # 16.384f

    const v20, 0x4183126f    # 16.384f

    const v15, 0x4149ca8b

    const v16, 0x4194567c

    const v17, 0x416d856e

    const v18, 0x418f621a

    invoke-virtual/range {v14 .. v20}, Landroid/graphics/Path;->cubicTo(FFFFFF)V

    invoke-virtual {v4, v6, v6}, Landroid/graphics/Path;->lineTo(FF)V

    invoke-virtual {v4}, Landroid/graphics/Path;->close()V

    aput-object v4, v1, v5

    new-array v1, v2, [F

    fill-array-data v1, :array_0

    iput-object v1, v0, Lio/avm/r7/l;->b:[F

    new-array v1, v2, [Landroid/graphics/Paint$Cap;

    sget-object v4, Landroid/graphics/Paint$Cap;->BUTT:Landroid/graphics/Paint$Cap;

    aput-object v4, v1, v3

    aput-object v4, v1, v5

    iput-object v1, v0, Lio/avm/r7/l;->c:[Landroid/graphics/Paint$Cap;

    new-array v1, v2, [Landroid/graphics/Paint$Join;

    sget-object v2, Landroid/graphics/Paint$Join;->MITER:Landroid/graphics/Paint$Join;

    aput-object v2, v1, v3

    aput-object v2, v1, v5

    iput-object v1, v0, Lio/avm/r7/l;->d:[Landroid/graphics/Paint$Join;

    :goto_0
    return-void

    :array_0
    .array-data 4
        0x0
        0x0
    .end array-data
.end method


# virtual methods
.method public final draw(Landroid/graphics/Canvas;)V
    .locals 7

    .line 1
    invoke-virtual {p1}, Landroid/graphics/Canvas;->save()I

    .line 2
    .line 3
    .line 4
    move-result v0

    .line 5
    invoke-virtual {p0}, Landroid/graphics/drawable/Drawable;->getBounds()Landroid/graphics/Rect;

    .line 6
    .line 7
    .line 8
    move-result-object v1

    .line 9
    iget v2, v1, Landroid/graphics/Rect;->left:I

    .line 10
    .line 11
    int-to-float v2, v2

    .line 12
    iget v3, v1, Landroid/graphics/Rect;->top:I

    .line 13
    .line 14
    int-to-float v3, v3

    .line 15
    invoke-virtual {p1, v2, v3}, Landroid/graphics/Canvas;->translate(FF)V

    .line 16
    .line 17
    .line 18
    invoke-virtual {v1}, Landroid/graphics/Rect;->width()I

    .line 19
    .line 20
    .line 21
    move-result v2

    .line 22
    int-to-float v2, v2

    .line 23
    const/high16 v3, 0x41c00000    # 24.0f

    .line 24
    .line 25
    div-float/2addr v2, v3

    .line 26
    invoke-virtual {v1}, Landroid/graphics/Rect;->height()I

    .line 27
    .line 28
    .line 29
    move-result v1

    .line 30
    int-to-float v1, v1

    .line 31
    div-float/2addr v1, v3

    .line 32
    invoke-virtual {p1, v2, v1}, Landroid/graphics/Canvas;->scale(FF)V

    .line 33
    .line 34
    .line 35
    const/4 v1, 0x0

    .line 36
    :goto_0
    iget-object v2, p0, Lio/avm/r7/l;->a:[Landroid/graphics/Path;

    .line 37
    .line 38
    array-length v3, v2

    .line 39
    if-ge v1, v3, :cond_1

    .line 40
    .line 41
    iget-object v3, p0, Lio/avm/r7/l;->e:Landroid/graphics/Paint;

    .line 42
    .line 43
    iget-object v4, p0, Lio/avm/r7/l;->b:[F

    .line 44
    .line 45
    aget v5, v4, v1

    .line 46
    .line 47
    const/4 v6, 0x0

    .line 48
    cmpl-float v5, v5, v6

    .line 49
    .line 50
    if-nez v5, :cond_0

    .line 51
    .line 52
    sget-object v5, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;

    .line 53
    .line 54
    goto :goto_1

    .line 55
    :cond_0
    sget-object v5, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;

    .line 56
    .line 57
    :goto_1
    invoke-virtual {v3, v5}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    .line 58
    .line 59
    .line 60
    aget v4, v4, v1

    .line 61
    .line 62
    invoke-virtual {v3, v4}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 63
    .line 64
    .line 65
    iget-object v4, p0, Lio/avm/r7/l;->c:[Landroid/graphics/Paint$Cap;

    .line 66
    .line 67
    aget-object v4, v4, v1

    .line 68
    .line 69
    invoke-virtual {v3, v4}, Landroid/graphics/Paint;->setStrokeCap(Landroid/graphics/Paint$Cap;)V

    .line 70
    .line 71
    .line 72
    iget-object v4, p0, Lio/avm/r7/l;->d:[Landroid/graphics/Paint$Join;

    .line 73
    .line 74
    aget-object v4, v4, v1

    .line 75
    .line 76
    invoke-virtual {v3, v4}, Landroid/graphics/Paint;->setStrokeJoin(Landroid/graphics/Paint$Join;)V

    .line 77
    .line 78
    .line 79
    aget-object v2, v2, v1

    .line 80
    .line 81
    invoke-virtual {p1, v2, v3}, Landroid/graphics/Canvas;->drawPath(Landroid/graphics/Path;Landroid/graphics/Paint;)V

    .line 82
    .line 83
    .line 84
    add-int/lit8 v1, v1, 0x1

    .line 85
    .line 86
    goto :goto_0

    .line 87
    :cond_1
    invoke-virtual {p1, v0}, Landroid/graphics/Canvas;->restoreToCount(I)V

    .line 88
    .line 89
    .line 90
    return-void
.end method

.method public final getOpacity()I
    .locals 1

    .line 1
    const/4 v0, -0x3

    .line 2
    return v0
.end method

.method public final setAlpha(I)V
    .locals 1

    .line 1
    iget-object v0, p0, Lio/avm/r7/l;->e:Landroid/graphics/Paint;

    .line 2
    .line 3
    invoke-virtual {v0, p1}, Landroid/graphics/Paint;->setAlpha(I)V

    .line 4
    .line 5
    .line 6
    invoke-virtual {p0}, Landroid/graphics/drawable/Drawable;->invalidateSelf()V

    .line 7
    .line 8
    .line 9
    return-void
.end method

.method public final setColorFilter(Landroid/graphics/ColorFilter;)V
    .locals 1

    .line 1
    iget-object v0, p0, Lio/avm/r7/l;->e:Landroid/graphics/Paint;

    .line 2
    .line 3
    invoke-virtual {v0, p1}, Landroid/graphics/Paint;->setColorFilter(Landroid/graphics/ColorFilter;)Landroid/graphics/ColorFilter;

    .line 4
    .line 5
    .line 6
    invoke-virtual {p0}, Landroid/graphics/drawable/Drawable;->invalidateSelf()V

    .line 7
    .line 8
    .line 9
    return-void
.end method
