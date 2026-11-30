.class public final Lcom/apkvision/mc4av/Signature;
.super Landroid/view/View;
.source "Signature.java"


# static fields
.field private static final GREY:I

.field private static final MAIN:Landroid/os/Handler;

.field private static final RED:I

.field private static shown:Landroid/view/View;


# instance fields
.field private final by:Landroid/graphics/Paint;

.field private final dp:F

.field private final line:Landroid/graphics/Paint;

.field private final star:Landroid/graphics/Paint;

.field private final title:Landroid/graphics/Paint;


# direct methods
.method static constructor <clinit>()V
    .locals 3

    .line 30
    const/16 v0, 0x14

    const/16 v1, 0x1e

    const/16 v2, 0xc8

    invoke-static {v2, v0, v1}, Landroid/graphics/Color;->rgb(III)I

    move-result v0

    sput v0, Lcom/apkvision/mc4av/Signature;->RED:I

    .line 31
    invoke-static {v2, v2, v2}, Landroid/graphics/Color;->rgb(III)I

    move-result v0

    sput v0, Lcom/apkvision/mc4av/Signature;->GREY:I

    .line 32
    new-instance v0, Landroid/os/Handler;

    invoke-static {}, Landroid/os/Looper;->getMainLooper()Landroid/os/Looper;

    move-result-object v1

    invoke-direct {v0, v1}, Landroid/os/Handler;-><init>(Landroid/os/Looper;)V

    sput-object v0, Lcom/apkvision/mc4av/Signature;->MAIN:Landroid/os/Handler;

    return-void
.end method

.method constructor <init>(Landroid/content/Context;)V
    .locals 11

    .line 42
    invoke-direct {p0, p1}, Landroid/view/View;-><init>(Landroid/content/Context;)V

    .line 36
    new-instance v0, Landroid/graphics/Paint;

    const/4 v1, 0x1

    invoke-direct {v0, v1}, Landroid/graphics/Paint;-><init>(I)V

    iput-object v0, p0, Lcom/apkvision/mc4av/Signature;->title:Landroid/graphics/Paint;

    .line 37
    new-instance v0, Landroid/graphics/Paint;

    invoke-direct {v0, v1}, Landroid/graphics/Paint;-><init>(I)V

    iput-object v0, p0, Lcom/apkvision/mc4av/Signature;->by:Landroid/graphics/Paint;

    .line 38
    new-instance v0, Landroid/graphics/Paint;

    invoke-direct {v0, v1}, Landroid/graphics/Paint;-><init>(I)V

    iput-object v0, p0, Lcom/apkvision/mc4av/Signature;->line:Landroid/graphics/Paint;

    .line 39
    new-instance v0, Landroid/graphics/Paint;

    invoke-direct {v0, v1}, Landroid/graphics/Paint;-><init>(I)V

    iput-object v0, p0, Lcom/apkvision/mc4av/Signature;->star:Landroid/graphics/Paint;

    .line 43
    invoke-virtual {p1}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;

    move-result-object p1

    invoke-virtual {p1}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;

    move-result-object p1

    iget p1, p1, Landroid/util/DisplayMetrics;->density:F

    iput p1, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    .line 44
    const-string p1, "sans-serif-condensed"

    invoke-static {p1, v1}, Landroid/graphics/Typeface;->create(Ljava/lang/String;I)Landroid/graphics/Typeface;

    move-result-object p1

    .line 46
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->title:Landroid/graphics/Paint;

    invoke-virtual {v0, p1}, Landroid/graphics/Paint;->setTypeface(Landroid/graphics/Typeface;)Landroid/graphics/Typeface;

    .line 47
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->title:Landroid/graphics/Paint;

    const/high16 v2, 0x42080000    # 34.0f

    iget v3, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    mul-float/2addr v3, v2

    invoke-virtual {v0, v3}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 48
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->title:Landroid/graphics/Paint;

    const v2, 0x3df5c28f    # 0.12f

    invoke-virtual {v0, v2}, Landroid/graphics/Paint;->setLetterSpacing(F)V

    .line 49
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->title:Landroid/graphics/Paint;

    sget-object v2, Landroid/graphics/Paint$Align;->RIGHT:Landroid/graphics/Paint$Align;

    invoke-virtual {v0, v2}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 50
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->title:Landroid/graphics/Paint;

    const/4 v2, -0x1

    invoke-virtual {v0, v2}, Landroid/graphics/Paint;->setColor(I)V

    .line 51
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->title:Landroid/graphics/Paint;

    const/high16 v3, 0x41000000    # 8.0f

    iget v4, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    mul-float/2addr v4, v3

    iget v3, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    const/high16 v5, 0x40000000    # 2.0f

    mul-float/2addr v3, v5

    const/16 v6, 0xe6

    const/4 v7, 0x0

    invoke-static {v6, v7, v7, v7}, Landroid/graphics/Color;->argb(IIII)I

    move-result v8

    const/4 v9, 0x0

    invoke-virtual {v0, v4, v9, v3, v8}, Landroid/graphics/Paint;->setShadowLayer(FFFI)V

    .line 53
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->by:Landroid/graphics/Paint;

    invoke-virtual {v0, p1}, Landroid/graphics/Paint;->setTypeface(Landroid/graphics/Typeface;)Landroid/graphics/Typeface;

    .line 54
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->by:Landroid/graphics/Paint;

    const/high16 v3, 0x41700000    # 15.0f

    iget v4, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    mul-float/2addr v4, v3

    invoke-virtual {v0, v4}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 55
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->by:Landroid/graphics/Paint;

    const/high16 v3, 0x3e800000    # 0.25f

    invoke-virtual {v0, v3}, Landroid/graphics/Paint;->setLetterSpacing(F)V

    .line 56
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->by:Landroid/graphics/Paint;

    sget-object v3, Landroid/graphics/Paint$Align;->RIGHT:Landroid/graphics/Paint$Align;

    invoke-virtual {v0, v3}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 57
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->by:Landroid/graphics/Paint;

    sget v3, Lcom/apkvision/mc4av/Signature;->GREY:I

    invoke-virtual {v0, v3}, Landroid/graphics/Paint;->setColor(I)V

    .line 58
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->by:Landroid/graphics/Paint;

    const/high16 v3, 0x40c00000    # 6.0f

    iget v4, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    mul-float/2addr v4, v3

    iget v3, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    const/high16 v8, 0x3f800000    # 1.0f

    mul-float/2addr v3, v8

    invoke-static {v6, v7, v7, v7}, Landroid/graphics/Color;->argb(IIII)I

    move-result v10

    invoke-virtual {v0, v4, v9, v3, v10}, Landroid/graphics/Paint;->setShadowLayer(FFFI)V

    .line 60
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->line:Landroid/graphics/Paint;

    iget v3, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    mul-float/2addr v3, v5

    invoke-virtual {v0, v3}, Landroid/graphics/Paint;->setStrokeWidth(F)V

    .line 62
    iget-object v0, p0, Lcom/apkvision/mc4av/Signature;->star:Landroid/graphics/Paint;

    invoke-virtual {v0, p1}, Landroid/graphics/Paint;->setTypeface(Landroid/graphics/Typeface;)Landroid/graphics/Typeface;

    .line 63
    iget-object p1, p0, Lcom/apkvision/mc4av/Signature;->star:Landroid/graphics/Paint;

    const/high16 v0, 0x41800000    # 16.0f

    iget v3, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    mul-float/2addr v3, v0

    invoke-virtual {p1, v3}, Landroid/graphics/Paint;->setTextSize(F)V

    .line 64
    iget-object p1, p0, Lcom/apkvision/mc4av/Signature;->star:Landroid/graphics/Paint;

    sget-object v0, Landroid/graphics/Paint$Align;->CENTER:Landroid/graphics/Paint$Align;

    invoke-virtual {p1, v0}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V

    .line 65
    iget-object p1, p0, Lcom/apkvision/mc4av/Signature;->star:Landroid/graphics/Paint;

    invoke-virtual {p1, v2}, Landroid/graphics/Paint;->setColor(I)V

    .line 66
    iget-object p1, p0, Lcom/apkvision/mc4av/Signature;->star:Landroid/graphics/Paint;

    const/high16 v0, 0x40800000    # 4.0f

    iget v2, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    mul-float/2addr v2, v0

    iget v0, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    mul-float/2addr v0, v8

    invoke-static {v6, v7, v7, v7}, Landroid/graphics/Color;->argb(IIII)I

    move-result v3

    invoke-virtual {p1, v2, v9, v0, v3}, Landroid/graphics/Paint;->setShadowLayer(FFFI)V

    .line 68
    const/4 p1, 0x0

    invoke-virtual {p0, v1, p1}, Lcom/apkvision/mc4av/Signature;->setLayerType(ILandroid/graphics/Paint;)V

    .line 69
    return-void
.end method

.method static synthetic access$000()V
    .locals 0

    .line 29
    invoke-static {}, Lcom/apkvision/mc4av/Signature;->show()V

    return-void
.end method

.method static synthetic access$100()V
    .locals 0

    .line 29
    invoke-static {}, Lcom/apkvision/mc4av/Signature;->hide()V

    return-void
.end method

.method private static hide()V
    .locals 4

    .line 104
    sget-object v0, Lcom/apkvision/mc4av/Signature;->shown:Landroid/view/View;

    .line 105
    if-nez v0, :cond_0

    return-void

    .line 106
    :cond_0
    const/4 v1, 0x0

    sput-object v1, Lcom/apkvision/mc4av/Signature;->shown:Landroid/view/View;

    .line 107
    invoke-virtual {v0}, Landroid/view/View;->animate()Landroid/view/ViewPropertyAnimator;

    move-result-object v1

    invoke-virtual {v1}, Landroid/view/ViewPropertyAnimator;->cancel()V

    .line 108
    invoke-virtual {v0}, Landroid/view/View;->animate()Landroid/view/ViewPropertyAnimator;

    move-result-object v1

    const/4 v2, 0x0

    invoke-virtual {v1, v2}, Landroid/view/ViewPropertyAnimator;->alpha(F)Landroid/view/ViewPropertyAnimator;

    move-result-object v1

    const-wide/16 v2, 0xfa

    invoke-virtual {v1, v2, v3}, Landroid/view/ViewPropertyAnimator;->setDuration(J)Landroid/view/ViewPropertyAnimator;

    move-result-object v1

    new-instance v2, Lcom/apkvision/mc4av/Signature$2;

    invoke-direct {v2, v0}, Lcom/apkvision/mc4av/Signature$2;-><init>(Landroid/view/View;)V

    invoke-virtual {v1, v2}, Landroid/view/ViewPropertyAnimator;->withEndAction(Ljava/lang/Runnable;)Landroid/view/ViewPropertyAnimator;

    .line 114
    return-void
.end method

.method public static onMenu(Z)V
    .locals 2

    .line 73
    sget-object v0, Lcom/apkvision/mc4av/Signature;->MAIN:Landroid/os/Handler;

    new-instance v1, Lcom/apkvision/mc4av/Signature$1;

    invoke-direct {v1, p0}, Lcom/apkvision/mc4av/Signature$1;-><init>(Z)V

    invoke-virtual {v0, v1}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z

    .line 80
    return-void
.end method

.method private static show()V
    .locals 7

    .line 83
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    .line 84
    if-eqz v0, :cond_4

    invoke-virtual {v0}, Landroid/app/Activity;->isFinishing()Z

    move-result v1

    if-nez v1, :cond_4

    sget-object v1, Lcom/apkvision/mc4av/Signature;->shown:Landroid/view/View;

    if-eqz v1, :cond_0

    goto :goto_1

    .line 85
    :cond_0
    invoke-virtual {v0}, Landroid/app/Activity;->getWindow()Landroid/view/Window;

    move-result-object v1

    invoke-virtual {v1}, Landroid/view/Window;->peekDecorView()Landroid/view/View;

    move-result-object v1

    .line 86
    instance-of v2, v1, Landroid/view/ViewGroup;

    if-nez v2, :cond_1

    return-void

    .line 87
    :cond_1
    invoke-virtual {v1}, Landroid/view/View;->getWidth()I

    move-result v2

    invoke-virtual {v1}, Landroid/view/View;->getHeight()I

    move-result v3

    .line 88
    if-lez v2, :cond_3

    if-gtz v3, :cond_2

    goto :goto_0

    .line 89
    :cond_2
    new-instance v4, Lcom/apkvision/mc4av/Signature;

    invoke-direct {v4, v0}, Lcom/apkvision/mc4av/Signature;-><init>(Landroid/content/Context;)V

    .line 90
    new-instance v0, Landroid/widget/FrameLayout$LayoutParams;

    const v5, 0x800055

    const/4 v6, -0x2

    invoke-direct {v0, v6, v6, v5}, Landroid/widget/FrameLayout$LayoutParams;-><init>(III)V

    iget v2, v4, Lcom/apkvision/mc4av/Signature;->dp:F

    const/high16 v3, 0x41400000    # 12.0f

    mul-float/2addr v2, v3

    invoke-static {v2}, Ljava/lang/Math;->round(F)I

    move-result v2

    iput v2, v0, Landroid/widget/FrameLayout$LayoutParams;->rightMargin:I

    iput v2, v0, Landroid/widget/FrameLayout$LayoutParams;->bottomMargin:I

    .line 96
    check-cast v1, Landroid/view/ViewGroup;

    invoke-virtual {v1, v4, v0}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    .line 97
    const/4 v0, 0x0

    invoke-virtual {v4, v0}, Lcom/apkvision/mc4av/Signature;->setAlpha(F)V

    .line 98
    const/high16 v1, 0x41800000    # 16.0f

    iget v2, v4, Lcom/apkvision/mc4av/Signature;->dp:F

    mul-float/2addr v2, v1

    invoke-virtual {v4, v2}, Lcom/apkvision/mc4av/Signature;->setTranslationX(F)V

    .line 99
    invoke-virtual {v4}, Lcom/apkvision/mc4av/Signature;->animate()Landroid/view/ViewPropertyAnimator;

    move-result-object v1

    const/high16 v2, 0x3f800000    # 1.0f

    invoke-virtual {v1, v2}, Landroid/view/ViewPropertyAnimator;->alpha(F)Landroid/view/ViewPropertyAnimator;

    move-result-object v1

    invoke-virtual {v1, v0}, Landroid/view/ViewPropertyAnimator;->translationX(F)Landroid/view/ViewPropertyAnimator;

    move-result-object v0

    const-wide/16 v1, 0x2bc

    invoke-virtual {v0, v1, v2}, Landroid/view/ViewPropertyAnimator;->setDuration(J)Landroid/view/ViewPropertyAnimator;

    .line 100
    sput-object v4, Lcom/apkvision/mc4av/Signature;->shown:Landroid/view/View;

    .line 101
    return-void

    .line 88
    :cond_3
    :goto_0
    return-void

    .line 84
    :cond_4
    :goto_1
    return-void
.end method


# virtual methods
.method protected onDraw(Landroid/graphics/Canvas;)V
    .locals 5

    invoke-virtual {p0}, Landroid/view/View;->getWidth()I

    move-result v0

    int-to-float v0, v0

    iget v1, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    const/high16 v2, 0x40000000    # 2.0f

    mul-float v2, v2, v1

    sub-float/2addr v0, v2

    const/high16 v2, 0x41b00000    # 22.0f

    mul-float/2addr v1, v2

    iget-object v2, p0, Lcom/apkvision/mc4av/Signature;->by:Landroid/graphics/Paint;

    const-string v3, "APKVISION.ORG"

    invoke-virtual {p1, v3, v0, v1, v2}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    return-void
.end method

.method protected onMeasure(II)V
    .locals 2

    iget v0, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    const/high16 v1, 0x43660000    # 230.0f

    mul-float v1, v1, v0

    float-to-int p1, v1

    const/high16 v1, 0x42000000    # 32.0f

    mul-float/2addr v0, v1

    float-to-int p2, v0

    invoke-virtual {p0, p1, p2}, Landroid/view/View;->setMeasuredDimension(II)V

    return-void
.end method

.method protected onSizeChanged(IIII)V
    .locals 8

    .line 124
    iget-object p2, p0, Lcom/apkvision/mc4av/Signature;->line:Landroid/graphics/Paint;

    new-instance v0, Landroid/graphics/LinearGradient;

    int-to-float v3, p1

    const/high16 p1, 0x435c0000    # 220.0f

    iget p3, p0, Lcom/apkvision/mc4av/Signature;->dp:F

    mul-float/2addr p3, p1

    sub-float v1, v3, p3

    sget v6, Lcom/apkvision/mc4av/Signature;->RED:I

    sget-object v7, Landroid/graphics/Shader$TileMode;->CLAMP:Landroid/graphics/Shader$TileMode;

    const/4 v2, 0x0

    const/4 v4, 0x0

    const/4 v5, 0x0

    invoke-direct/range {v0 .. v7}, Landroid/graphics/LinearGradient;-><init>(FFFFIILandroid/graphics/Shader$TileMode;)V

    invoke-virtual {p2, v0}, Landroid/graphics/Paint;->setShader(Landroid/graphics/Shader;)Landroid/graphics/Shader;

    .line 125
    return-void
.end method
