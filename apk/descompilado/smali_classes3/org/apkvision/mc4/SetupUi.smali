.class public final Lorg/apkvision/mc4/SetupUi;
.super Ljava/lang/Object;
.source "SetupUi.java"


# direct methods
.method public constructor <init>()V
    .locals 0

    .line 16
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static create(Landroid/app/Activity;Landroid/widget/ProgressBar;Landroid/widget/TextView;)Landroid/view/View;
    .locals 9

    .line 22
    new-instance v0, Landroid/widget/FrameLayout;

    invoke-direct {v0, p0}, Landroid/widget/FrameLayout;-><init>(Landroid/content/Context;)V

    const/16 v1, 0xf

    const/16 v2, 0x16

    const/16 v3, 0xa

    invoke-static {v3, v1, v2}, Landroid/graphics/Color;->rgb(III)I

    move-result v1

    invoke-virtual {v0, v1}, Landroid/widget/FrameLayout;->setBackgroundColor(I)V

    .line 23
    new-instance v1, Landroid/widget/LinearLayout;

    invoke-direct {v1, p0}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V

    const/4 v2, 0x1

    invoke-virtual {v1, v2}, Landroid/widget/LinearLayout;->setOrientation(I)V

    const/high16 v3, 0x41e00000    # 28.0f

    .line 24
    invoke-static {p0, v3}, Lorg/apkvision/mc4/SetupUi;->dp(Landroid/app/Activity;F)I

    move-result v3

    invoke-virtual {v1, v3, v3, v3, v3}, Landroid/widget/LinearLayout;->setPadding(IIII)V

    .line 25
    new-instance v3, Landroid/graphics/drawable/GradientDrawable;

    invoke-direct {v3}, Landroid/graphics/drawable/GradientDrawable;-><init>()V

    const/16 v4, 0x1b

    const/16 v5, 0x26

    const/16 v6, 0x13

    invoke-static {v6, v4, v5}, Landroid/graphics/Color;->rgb(III)I

    move-result v4

    invoke-virtual {v3, v4}, Landroid/graphics/drawable/GradientDrawable;->setColor(I)V

    const/high16 v4, 0x41900000    # 18.0f

    .line 26
    invoke-static {p0, v4}, Lorg/apkvision/mc4/SetupUi;->dp(Landroid/app/Activity;F)I

    move-result v4

    int-to-float v4, v4

    invoke-virtual {v3, v4}, Landroid/graphics/drawable/GradientDrawable;->setCornerRadius(F)V

    const/high16 v4, 0x3f800000    # 1.0f

    invoke-static {p0, v4}, Lorg/apkvision/mc4/SetupUi;->dp(Landroid/app/Activity;F)I

    move-result v5

    const/16 v6, 0x37

    const/16 v7, 0x47

    const/16 v8, 0x2a

    invoke-static {v8, v6, v7}, Landroid/graphics/Color;->rgb(III)I

    move-result v6

    invoke-virtual {v3, v5, v6}, Landroid/graphics/drawable/GradientDrawable;->setStroke(II)V

    invoke-virtual {v1, v3}, Landroid/widget/LinearLayout;->setBackground(Landroid/graphics/drawable/Drawable;)V

    .line 27
    invoke-virtual {p0}, Landroid/app/Activity;->getResources()Landroid/content/res/Resources;

    move-result-object v3

    invoke-virtual {v3}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;

    move-result-object v3

    iget v3, v3, Landroid/util/DisplayMetrics;->widthPixels:I

    .line 28
    new-instance v5, Landroid/widget/FrameLayout$LayoutParams;

    const/high16 v6, 0x44020000    # 520.0f

    invoke-static {p0, v6}, Lorg/apkvision/mc4/SetupUi;->dp(Landroid/app/Activity;F)I

    move-result v6

    const/high16 v7, 0x42400000    # 48.0f

    invoke-static {p0, v7}, Lorg/apkvision/mc4/SetupUi;->dp(Landroid/app/Activity;F)I

    move-result v7

    sub-int/2addr v3, v7

    invoke-static {v6, v3}, Ljava/lang/Math;->min(II)I

    move-result v3

    const/4 v6, -0x2

    const/16 v7, 0x11

    invoke-direct {v5, v3, v6, v7}, Landroid/widget/FrameLayout$LayoutParams;-><init>(III)V

    .line 29
    invoke-virtual {v0, v1, v5}, Landroid/widget/FrameLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    .line 30
    const-string v3, "MODERN COMBAT 4"

    const/16 v5, 0x17

    const/4 v6, -0x1

    invoke-static {p0, v3, v5, v6}, Lorg/apkvision/mc4/SetupUi;->text(Landroid/app/Activity;Ljava/lang/String;II)Landroid/widget/TextView;

    move-result-object v3

    const-string v5, "sans-serif-condensed"

    invoke-static {v5, v2}, Landroid/graphics/Typeface;->create(Ljava/lang/String;I)Landroid/graphics/Typeface;

    move-result-object v2

    invoke-virtual {v3, v2}, Landroid/widget/TextView;->setTypeface(Landroid/graphics/Typeface;)V

    const/high16 v2, 0x41100000    # 9.0f

    .line 31
    invoke-static {p0, v2}, Lorg/apkvision/mc4/SetupUi;->dp(Landroid/app/Activity;F)I

    move-result v2

    const/4 v5, 0x0

    invoke-virtual {v3, v5, v5, v5, v2}, Landroid/widget/TextView;->setPadding(IIII)V

    invoke-virtual {v1, v3}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    const/16 v2, 0xb1

    const/16 v3, 0xc3

    const/16 v7, 0xa3

    .line 32
    invoke-static {v7, v2, v3}, Landroid/graphics/Color;->rgb(III)I

    move-result v2

    const-string v3, "Preparing the game for its first launch.\nPlease keep this window open until it finishes."

    const/16 v7, 0xe

    invoke-static {p0, v3, v7, v2}, Lorg/apkvision/mc4/SetupUi;->text(Landroid/app/Activity;Ljava/lang/String;II)Landroid/widget/TextView;

    move-result-object v2

    const/high16 v3, 0x40400000    # 3.0f

    .line 33
    invoke-static {p0, v3}, Lorg/apkvision/mc4/SetupUi;->dp(Landroid/app/Activity;F)I

    move-result v3

    int-to-float v3, v3

    invoke-virtual {v2, v3, v4}, Landroid/widget/TextView;->setLineSpacing(FF)V

    invoke-virtual {v1, v2}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    const/16 v2, 0x64

    .line 34
    invoke-virtual {p1, v2}, Landroid/widget/ProgressBar;->setMax(I)V

    invoke-virtual {p1, v5}, Landroid/widget/ProgressBar;->setIndeterminate(Z)V

    const/16 v2, 0x5e

    const/16 v3, 0x52

    const/16 v4, 0xef

    .line 35
    invoke-static {v4, v2, v3}, Landroid/graphics/Color;->rgb(III)I

    move-result v2

    invoke-static {v2}, Landroid/content/res/ColorStateList;->valueOf(I)Landroid/content/res/ColorStateList;

    move-result-object v2

    invoke-virtual {p1, v2}, Landroid/widget/ProgressBar;->setProgressTintList(Landroid/content/res/ColorStateList;)V

    const/16 v2, 0x3b

    const/16 v3, 0x4d

    const/16 v7, 0x2d

    .line 36
    invoke-static {v7, v2, v3}, Landroid/graphics/Color;->rgb(III)I

    move-result v2

    invoke-static {v2}, Landroid/content/res/ColorStateList;->valueOf(I)Landroid/content/res/ColorStateList;

    move-result-object v2

    invoke-virtual {p1, v2}, Landroid/widget/ProgressBar;->setProgressBackgroundTintList(Landroid/content/res/ColorStateList;)V

    .line 37
    new-instance v2, Landroid/widget/LinearLayout$LayoutParams;

    const/high16 v3, 0x40e00000    # 7.0f

    invoke-static {p0, v3}, Lorg/apkvision/mc4/SetupUi;->dp(Landroid/app/Activity;F)I

    move-result v3

    invoke-direct {v2, v6, v3}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    const/high16 v3, 0x41c80000    # 25.0f

    invoke-static {p0, v3}, Lorg/apkvision/mc4/SetupUi;->dp(Landroid/app/Activity;F)I

    move-result v3

    iput v3, v2, Landroid/widget/LinearLayout$LayoutParams;->topMargin:I

    const/high16 v3, 0x41400000    # 12.0f

    invoke-static {p0, v3}, Lorg/apkvision/mc4/SetupUi;->dp(Landroid/app/Activity;F)I

    move-result v3

    iput v3, v2, Landroid/widget/LinearLayout$LayoutParams;->bottomMargin:I

    invoke-virtual {v1, p1, v2}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    .line 38
    const-string p1, "Preparing game files\u2026"

    invoke-virtual {p2, p1}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    const/high16 p1, 0x41500000    # 13.0f

    invoke-virtual {p2, p1}, Landroid/widget/TextView;->setTextSize(F)V

    const/16 p1, 0xdd

    const/16 v2, 0xe5

    invoke-static {p1, v2, v4}, Landroid/graphics/Color;->rgb(III)I

    move-result p1

    invoke-virtual {p2, p1}, Landroid/widget/TextView;->setTextColor(I)V

    invoke-virtual {v1, p2}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    const/16 p1, 0x8d

    const/16 p2, 0xa4

    const/16 v2, 0x7b

    .line 39
    invoke-static {v2, p1, p2}, Landroid/graphics/Color;->rgb(III)I

    move-result p1

    const-string p2, "APKVISION.ORG"

    const/16 v2, 0xb

    invoke-static {p0, p2, v2, p1}, Lorg/apkvision/mc4/SetupUi;->text(Landroid/app/Activity;Ljava/lang/String;II)Landroid/widget/TextView;

    move-result-object p1

    const p2, 0x3dcccccd    # 0.1f

    invoke-virtual {p1, p2}, Landroid/widget/TextView;->setLetterSpacing(F)V

    const/4 p2, 0x5

    .line 40
    invoke-virtual {p1, p2}, Landroid/widget/TextView;->setGravity(I)V

    const/high16 p2, 0x41b80000    # 23.0f

    invoke-static {p0, p2}, Lorg/apkvision/mc4/SetupUi;->dp(Landroid/app/Activity;F)I

    move-result p0

    invoke-virtual {p1, v5, p0, v5, v5}, Landroid/widget/TextView;->setPadding(IIII)V

    invoke-virtual {v1, p1}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    return-object v0
.end method

.method private static dp(Landroid/app/Activity;F)I
    .locals 0

    .line 17
    invoke-virtual {p0}, Landroid/app/Activity;->getResources()Landroid/content/res/Resources;

    move-result-object p0

    invoke-virtual {p0}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;

    move-result-object p0

    iget p0, p0, Landroid/util/DisplayMetrics;->density:F

    mul-float/2addr p1, p0

    invoke-static {p1}, Ljava/lang/Math;->round(F)I

    move-result p0

    return p0
.end method

.method private static text(Landroid/app/Activity;Ljava/lang/String;II)Landroid/widget/TextView;
    .locals 1

    .line 19
    new-instance v0, Landroid/widget/TextView;

    invoke-direct {v0, p0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V

    invoke-virtual {v0, p1}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    int-to-float p0, p2

    invoke-virtual {v0, p0}, Landroid/widget/TextView;->setTextSize(F)V

    invoke-virtual {v0, p3}, Landroid/widget/TextView;->setTextColor(I)V

    return-object v0
.end method
