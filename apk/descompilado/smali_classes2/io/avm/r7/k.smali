.class public final Lio/avm/r7/k;
.super Landroid/app/Dialog;
.source "SourceFile"


# instance fields
.field public final a:Landroid/app/Activity;

.field public final b:Lio/avm/r7/c;

.field public c:I

.field public d:I

.field public e:I

.field public f:I

.field public g:I

.field public h:I

.field public final i:I

.field public j:Z

.field public k:Z


# direct methods
.method public constructor <init>(Landroid/app/Activity;Lio/avm/r7/c;)V
    .locals 3

    .line 1
    const v0, 0x103023c

    .line 2
    .line 3
    .line 4
    invoke-direct {p0, p1, v0}, Landroid/app/Dialog;-><init>(Landroid/content/Context;I)V

    .line 5
    .line 6
    .line 7
    const/16 v0, 0xff

    .line 8
    .line 9
    const/16 v1, 0x98

    .line 10
    .line 11
    const/4 v2, 0x0

    .line 12
    invoke-static {v0, v1, v2}, Landroid/graphics/Color;->rgb(III)I

    .line 13
    .line 14
    .line 15
    move-result v0

    .line 16
    iput v0, p0, Lio/avm/r7/k;->i:I

    .line 17
    .line 18
    iput-object p1, p0, Lio/avm/r7/k;->a:Landroid/app/Activity;

    .line 19
    .line 20
    iput-object p2, p0, Lio/avm/r7/k;->b:Lio/avm/r7/c;

    .line 21
    .line 22
    const/4 p1, 0x1

    .line 23
    invoke-virtual {p0, p1}, Landroid/app/Dialog;->requestWindowFeature(I)Z

    .line 24
    .line 25
    .line 26
    invoke-virtual {p0, v2}, Landroid/app/Dialog;->setCanceledOnTouchOutside(Z)V

    .line 27
    .line 28
    .line 29
    return-void
.end method


# virtual methods
.method public final a(Ljava/lang/String;ZIZLandroid/view/View$OnClickListener;)Landroid/widget/FrameLayout;
    .locals 10

    const/16 v0, 0x14

    if-eqz p2, :cond_0

    const/16 v1, 0x1a

    const/16 v2, 0x21

    invoke-static {v0, v1, v2}, Landroid/graphics/Color;->rgb(III)I

    move-result v1

    goto :goto_0

    :cond_0
    iget v1, p0, Lio/avm/r7/k;->c:I

    :goto_0
    new-instance v2, Landroid/widget/FrameLayout;

    iget-object v3, p0, Lio/avm/r7/k;->a:Landroid/app/Activity;

    invoke-direct {v2, v3}, Landroid/widget/FrameLayout;-><init>(Landroid/content/Context;)V

    const/16 v3, 0x32

    invoke-virtual {p0, v3}, Lio/avm/r7/k;->b(I)I

    move-result v3

    invoke-virtual {v2, v3}, Landroid/view/View;->setMinimumHeight(I)V

    const/16 v3, 0x10

    invoke-virtual {p0, v3}, Lio/avm/r7/k;->b(I)I

    move-result v4

    const/16 v5, 0xc

    invoke-virtual {p0, v5}, Lio/avm/r7/k;->b(I)I

    move-result v6

    invoke-virtual {p0, v3}, Lio/avm/r7/k;->b(I)I

    move-result v7

    invoke-virtual {p0, v5}, Lio/avm/r7/k;->b(I)I

    move-result v5

    invoke-virtual {v2, v4, v6, v7, v5}, Landroid/view/View;->setPadding(IIII)V

    invoke-virtual {p0}, Lio/avm/r7/k;->f()Landroid/widget/LinearLayout;

    move-result-object v4

    const/16 v5, 0x11

    invoke-virtual {v4, v5}, Landroid/widget/LinearLayout;->setGravity(I)V

    const/4 v6, 0x4

    invoke-virtual {v4, v6}, Landroid/view/View;->setImportantForAccessibility(I)V

    invoke-virtual {p0, p1, v3, v1, p2}, Lio/avm/r7/k;->i(Ljava/lang/String;IIZ)Landroid/widget/TextView;

    move-result-object v3

    invoke-virtual {v3, v5}, Landroid/widget/TextView;->setGravity(I)V

    const/4 v6, 0x3

    invoke-virtual {v3, v6}, Landroid/widget/TextView;->setMaxLines(I)V

    const/4 v6, 0x0

    if-nez p3, :cond_1

    move-object p3, v6

    goto :goto_1

    :cond_1
    invoke-virtual {p0, p3, v0, v1}, Lio/avm/r7/k;->d(III)Landroid/widget/ImageView;

    move-result-object p3

    :goto_1
    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    invoke-virtual {p0, v0}, Lio/avm/r7/k;->b(I)I

    move-result v7

    invoke-virtual {p0, v0}, Lio/avm/r7/k;->b(I)I

    move-result v0

    invoke-direct {v1, v7, v0}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    const/16 v0, 0x8

    if-eqz p4, :cond_2

    invoke-virtual {p0, v0}, Lio/avm/r7/k;->b(I)I

    move-result v7

    invoke-virtual {v1, v7}, Landroid/view/ViewGroup$MarginLayoutParams;->setMarginEnd(I)V

    if-eqz p3, :cond_2

    invoke-virtual {v4, p3, v1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    :cond_2
    new-instance v7, Landroid/widget/LinearLayout$LayoutParams;

    const/4 v8, -0x2

    const/high16 v9, 0x3f800000    # 1.0f

    invoke-direct {v7, v8, v8, v9}, Landroid/widget/LinearLayout$LayoutParams;-><init>(IIF)V

    invoke-virtual {v4, v3, v7}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    if-nez p4, :cond_3

    invoke-virtual {p0, v0}, Lio/avm/r7/k;->b(I)I

    move-result p4

    invoke-virtual {v1, p4}, Landroid/view/ViewGroup$MarginLayoutParams;->setMarginStart(I)V

    if-eqz p3, :cond_3

    invoke-virtual {v4, p3, v1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    :cond_3
    new-instance p3, Landroid/widget/FrameLayout$LayoutParams;

    invoke-direct {p3, v8, v8, v5}, Landroid/widget/FrameLayout$LayoutParams;-><init>(III)V

    invoke-virtual {v2, v4, p3}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    invoke-virtual {v2, p1}, Landroid/view/View;->setContentDescription(Ljava/lang/CharSequence;)V

    new-instance p1, Landroid/graphics/drawable/RippleDrawable;

    const/high16 p3, 0x20000000

    invoke-static {p3}, Landroid/content/res/ColorStateList;->valueOf(I)Landroid/content/res/ColorStateList;

    move-result-object p3

    if-eqz p2, :cond_4

    iget p4, p0, Lio/avm/r7/k;->i:I

    goto :goto_2

    :cond_4
    const/4 p4, 0x0

    :goto_2
    const/4 v0, 0x1

    xor-int/2addr p2, v0

    const/16 v1, 0xe

    invoke-virtual {p0, p4, v1, p2}, Lio/avm/r7/k;->g(IIZ)Landroid/graphics/drawable/GradientDrawable;

    move-result-object p2

    invoke-direct {p1, p3, p2, v6}, Landroid/graphics/drawable/RippleDrawable;-><init>(Landroid/content/res/ColorStateList;Landroid/graphics/drawable/Drawable;Landroid/graphics/drawable/Drawable;)V

    invoke-virtual {v2, p1}, Landroid/view/View;->setBackground(Landroid/graphics/drawable/Drawable;)V

    invoke-virtual {v2, v0}, Landroid/view/View;->setFocusable(Z)V

    invoke-virtual {v2, v0}, Landroid/view/View;->setClickable(Z)V

    invoke-virtual {v2, p5}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V

    new-instance p1, Lio/avm/r7/j;

    .line 1
    invoke-direct {p1}, Landroid/view/View$AccessibilityDelegate;-><init>()V

    .line 2
    invoke-virtual {v2, p1}, Landroid/view/View;->setAccessibilityDelegate(Landroid/view/View$AccessibilityDelegate;)V

    return-object v2
.end method

.method public final b(I)I
    .locals 1

    .line 1
    int-to-float p1, p1

    .line 2
    iget-object v0, p0, Lio/avm/r7/k;->a:Landroid/app/Activity;

    .line 3
    .line 4
    invoke-virtual {v0}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;

    .line 5
    .line 6
    .line 7
    move-result-object v0

    .line 8
    invoke-virtual {v0}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;

    .line 9
    .line 10
    .line 11
    move-result-object v0

    .line 12
    iget v0, v0, Landroid/util/DisplayMetrics;->density:F

    .line 13
    .line 14
    mul-float p1, p1, v0

    .line 15
    .line 16
    invoke-static {p1}, Ljava/lang/Math;->round(F)I

    .line 17
    .line 18
    .line 19
    move-result p1

    .line 20
    return p1
.end method

.method public final c()V
    .locals 3

    .line 1
    invoke-virtual {p0}, Landroid/app/Dialog;->getWindow()Landroid/view/Window;

    .line 2
    .line 3
    .line 4
    move-result-object v0

    .line 5
    if-nez v0, :cond_0

    .line 6
    .line 7
    return-void

    .line 8
    :cond_0
    new-instance v1, Landroid/graphics/drawable/ColorDrawable;

    .line 9
    .line 10
    const/4 v2, 0x0

    .line 11
    invoke-direct {v1, v2}, Landroid/graphics/drawable/ColorDrawable;-><init>(I)V

    .line 12
    .line 13
    .line 14
    invoke-virtual {v0, v1}, Landroid/view/Window;->setBackgroundDrawable(Landroid/graphics/drawable/Drawable;)V

    .line 15
    .line 16
    .line 17
    const/4 v1, 0x2

    .line 18
    invoke-virtual {v0, v1}, Landroid/view/Window;->addFlags(I)V

    .line 19
    .line 20
    .line 21
    const v1, 0x3f147ae1    # 0.58f

    .line 22
    .line 23
    .line 24
    invoke-virtual {v0, v1}, Landroid/view/Window;->setDimAmount(F)V

    .line 25
    .line 26
    .line 27
    const/16 v1, 0x11

    .line 28
    .line 29
    invoke-virtual {v0, v1}, Landroid/view/Window;->setGravity(I)V

    .line 30
    .line 31
    .line 32
    iget v1, p0, Lio/avm/r7/k;->g:I

    .line 33
    .line 34
    const/4 v2, -0x2

    .line 35
    invoke-virtual {v0, v1, v2}, Landroid/view/Window;->setLayout(II)V

    .line 36
    .line 37
    .line 38
    return-void
.end method

.method public final d(III)Landroid/widget/ImageView;
    .locals 2

    new-instance v0, Landroid/widget/ImageView;

    iget-object v1, p0, Lio/avm/r7/k;->a:Landroid/app/Activity;

    invoke-direct {v0, v1}, Landroid/widget/ImageView;-><init>(Landroid/content/Context;)V

    .line 1
    new-instance v1, Lio/avm/r7/l;

    invoke-direct {v1, p1, p3}, Lio/avm/r7/l;-><init>(II)V

    .line 2
    invoke-virtual {v0, v1}, Landroid/widget/ImageView;->setImageDrawable(Landroid/graphics/drawable/Drawable;)V

    new-instance p1, Landroid/widget/LinearLayout$LayoutParams;

    invoke-virtual {p0, p2}, Lio/avm/r7/k;->b(I)I

    move-result p3

    invoke-virtual {p0, p2}, Lio/avm/r7/k;->b(I)I

    move-result p2

    invoke-direct {p1, p3, p2}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    invoke-virtual {v0, p1}, Landroid/view/View;->setLayoutParams(Landroid/view/ViewGroup$LayoutParams;)V

    const/4 p1, 0x2

    invoke-virtual {v0, p1}, Landroid/view/View;->setImportantForAccessibility(I)V

    return-object v0
.end method

.method public final e(Ljava/lang/String;Lorg/json/JSONObject;Z)V
    .locals 19

    move-object/from16 v6, p0

    move-object/from16 v0, p2

    move/from16 v7, p3

    .line 1
    iget-object v8, v6, Lio/avm/r7/k;->a:Landroid/app/Activity;

    invoke-virtual {v8}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;

    move-result-object v1

    invoke-virtual {v1}, Landroid/content/res/Resources;->getConfiguration()Landroid/content/res/Configuration;

    move-result-object v1

    iget v2, v1, Landroid/content/res/Configuration;->uiMode:I

    const/16 v3, 0x30

    and-int/2addr v2, v3

    const/4 v9, 0x1

    const/4 v10, 0x0

    const/16 v4, 0x20

    if-ne v2, v4, :cond_0

    const/4 v2, 0x1

    goto :goto_0

    :cond_0
    const/4 v2, 0x0

    :goto_0
    const/16 v5, 0x13

    const/16 v11, 0x12

    if-eqz v2, :cond_1

    invoke-static {v11}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v12

    goto :goto_1

    :cond_1
    invoke-static {v5}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v12

    :goto_1
    invoke-static {v12}, Landroid/graphics/Color;->parseColor(Ljava/lang/String;)I

    move-result v12

    iput v12, v6, Lio/avm/r7/k;->c:I

    const/16 v12, 0x15

    const/16 v13, 0x14

    if-eqz v2, :cond_2

    invoke-static {v13}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v14

    goto :goto_2

    :cond_2
    invoke-static {v12}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v14

    :goto_2
    invoke-static {v14}, Landroid/graphics/Color;->parseColor(Ljava/lang/String;)I

    move-result v14

    iput v14, v6, Lio/avm/r7/k;->d:I

    const/16 v14, 0x16

    if-eqz v2, :cond_3

    invoke-static {v14}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v15

    goto :goto_3

    :cond_3
    const/16 v15, 0x17

    invoke-static {v15}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v15

    :goto_3
    invoke-static {v15}, Landroid/graphics/Color;->parseColor(Ljava/lang/String;)I

    move-result v15

    iput v15, v6, Lio/avm/r7/k;->e:I

    const/16 v15, 0x18

    if-eqz v2, :cond_4

    invoke-static {v15}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    goto :goto_4

    :cond_4
    const/16 v2, 0x19

    invoke-static {v2}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    :goto_4
    invoke-static {v2}, Landroid/graphics/Color;->parseColor(Ljava/lang/String;)I

    move-result v2

    iput v2, v6, Lio/avm/r7/k;->f:I

    sget v2, Landroid/os/Build$VERSION;->SDK_INT:I

    if-lt v2, v15, :cond_5

    invoke-static {v1}, Lio/avm/r7/d;->a(Landroid/content/res/Configuration;)Landroid/os/LocaleList;

    move-result-object v16

    invoke-static/range {v16 .. v16}, Lio/avm/r7/d;->b(Landroid/os/LocaleList;)Ljava/util/Locale;

    move-result-object v16

    move-object/from16 v13, v16

    goto :goto_5

    :cond_5
    iget-object v13, v1, Landroid/content/res/Configuration;->locale:Ljava/util/Locale;

    :goto_5
    invoke-virtual {v13}, Ljava/util/Locale;->getLanguage()Ljava/lang/String;

    move-result-object v17

    invoke-static/range {v17 .. v17}, Lio/avm/r7/n;->a(Ljava/lang/String;)[Ljava/lang/String;

    move-result-object v17

    invoke-static {v13}, Landroid/text/TextUtils;->getLayoutDirectionFromLocale(Ljava/util/Locale;)I

    move-result v13

    if-ne v13, v9, :cond_6

    const/4 v13, 0x1

    goto :goto_6

    :cond_6
    const/4 v13, 0x0

    :goto_6
    iput-boolean v13, v6, Lio/avm/r7/k;->k:Z

    invoke-virtual {v8}, Landroid/app/Activity;->getWindow()Landroid/view/Window;

    move-result-object v13

    invoke-virtual {v13}, Landroid/view/Window;->getDecorView()Landroid/view/View;

    move-result-object v13

    invoke-virtual {v13}, Landroid/view/View;->getWidth()I

    move-result v13

    invoke-virtual {v8}, Landroid/app/Activity;->getWindow()Landroid/view/Window;

    move-result-object v18

    invoke-virtual/range {v18 .. v18}, Landroid/view/Window;->getDecorView()Landroid/view/View;

    move-result-object v18

    invoke-virtual/range {v18 .. v18}, Landroid/view/View;->getHeight()I

    move-result v18

    if-gtz v13, :cond_7

    invoke-virtual {v8}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;

    move-result-object v13

    invoke-virtual {v13}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;

    move-result-object v13

    iget v13, v13, Landroid/util/DisplayMetrics;->widthPixels:I

    :cond_7
    if-gtz v18, :cond_8

    invoke-virtual {v8}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;

    move-result-object v18

    invoke-virtual/range {v18 .. v18}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;

    move-result-object v12

    iget v12, v12, Landroid/util/DisplayMetrics;->heightPixels:I

    goto :goto_7

    :cond_8
    move/from16 v12, v18

    :goto_7
    const/16 v15, 0x2bc

    invoke-virtual {v6, v15}, Lio/avm/r7/k;->b(I)I

    move-result v15

    if-lt v13, v15, :cond_9

    if-le v13, v12, :cond_9

    iget v1, v1, Landroid/content/res/Configuration;->fontScale:F

    const v15, 0x3fa66666    # 1.3f

    cmpg-float v1, v1, v15

    if-gtz v1, :cond_9

    const/4 v1, 0x1

    goto :goto_8

    :cond_9
    const/4 v1, 0x0

    :goto_8
    iput-boolean v1, v6, Lio/avm/r7/k;->j:Z

    if-eqz v1, :cond_a

    int-to-float v1, v13

    const v13, 0x3f6147ae    # 0.88f

    mul-float v1, v1, v13

    invoke-static {v1}, Ljava/lang/Math;->round(F)I

    move-result v1

    const/16 v13, 0x384

    invoke-virtual {v6, v13}, Lio/avm/r7/k;->b(I)I

    move-result v13

    invoke-static {v1, v13}, Ljava/lang/Math;->min(II)I

    move-result v1

    goto :goto_9

    :cond_a
    invoke-virtual {v6, v4}, Lio/avm/r7/k;->b(I)I

    move-result v1

    sub-int/2addr v13, v1

    const/16 v1, 0x1b8

    invoke-virtual {v6, v1}, Lio/avm/r7/k;->b(I)I

    move-result v1

    invoke-static {v13, v1}, Ljava/lang/Math;->min(II)I

    move-result v1

    :goto_9
    iput v1, v6, Lio/avm/r7/k;->g:I

    const/16 v1, 0x8c

    invoke-virtual {v6, v1}, Lio/avm/r7/k;->b(I)I

    move-result v1

    invoke-virtual {v6, v4}, Lio/avm/r7/k;->b(I)I

    move-result v4

    sub-int/2addr v12, v4

    invoke-static {v1, v12}, Ljava/lang/Math;->max(II)I

    move-result v1

    iput v1, v6, Lio/avm/r7/k;->h:I

    new-instance v12, Lio/avm/r7/f;

    invoke-direct {v12, v6, v8}, Lio/avm/r7/f;-><init>(Lio/avm/r7/k;Landroid/content/Context;)V

    invoke-virtual {v12, v9}, Landroid/widget/LinearLayout;->setOrientation(I)V

    iget-boolean v1, v6, Lio/avm/r7/k;->k:Z

    invoke-virtual {v12, v1}, Landroid/view/View;->setLayoutDirection(I)V

    iget-boolean v1, v6, Lio/avm/r7/k;->j:Z

    if-eqz v1, :cond_b

    const/16 v1, 0x18

    goto :goto_a

    :cond_b
    const/16 v1, 0x14

    :goto_a
    invoke-virtual {v6, v1}, Lio/avm/r7/k;->b(I)I

    move-result v1

    const/16 v13, 0xc

    invoke-virtual {v6, v13}, Lio/avm/r7/k;->b(I)I

    move-result v4

    invoke-virtual {v6, v11}, Lio/avm/r7/k;->b(I)I

    move-result v15

    invoke-virtual {v12, v1, v4, v1, v15}, Landroid/view/View;->setPadding(IIII)V

    iget v1, v6, Lio/avm/r7/k;->f:I

    invoke-virtual {v6, v1, v14, v10}, Lio/avm/r7/k;->g(IIZ)Landroid/graphics/drawable/GradientDrawable;

    move-result-object v1

    invoke-virtual {v12, v1}, Landroid/view/View;->setBackground(Landroid/graphics/drawable/Drawable;)V

    const/16 v1, 0x1d

    if-lt v2, v1, :cond_c

    invoke-static {v12}, Lio/avm/r7/e;->a(Lio/avm/r7/f;)V

    :cond_c
    new-instance v1, Landroid/widget/FrameLayout;

    invoke-direct {v1, v8}, Landroid/widget/FrameLayout;-><init>(Landroid/content/Context;)V

    invoke-virtual {v1, v10}, Landroid/view/View;->setLayoutDirection(I)V

    const/16 v2, 0x1a

    invoke-static {v2}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v2

    iget v4, v6, Lio/avm/r7/k;->d:I

    invoke-virtual {v6, v2, v13, v4, v9}, Lio/avm/r7/k;->i(Ljava/lang/String;IIZ)Landroid/widget/TextView;

    move-result-object v2

    const v4, 0x3da3d70a    # 0.08f

    invoke-virtual {v2, v4}, Landroid/widget/TextView;->setLetterSpacing(F)V

    new-instance v4, Landroid/widget/FrameLayout$LayoutParams;

    const/4 v15, -0x2

    invoke-direct {v4, v15, v15, v5}, Landroid/widget/FrameLayout$LayoutParams;-><init>(III)V

    invoke-virtual {v1, v2, v4}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    iget v2, v6, Lio/avm/r7/k;->d:I

    const/4 v5, 0x5

    invoke-virtual {v6, v5, v3, v2}, Lio/avm/r7/k;->d(III)Landroid/widget/ImageView;

    move-result-object v2

    invoke-virtual {v6, v13}, Lio/avm/r7/k;->b(I)I

    move-result v4

    invoke-virtual {v6, v13}, Lio/avm/r7/k;->b(I)I

    move-result v5

    invoke-virtual {v6, v13}, Lio/avm/r7/k;->b(I)I

    move-result v11

    invoke-virtual {v6, v13}, Lio/avm/r7/k;->b(I)I

    move-result v15

    invoke-virtual {v2, v4, v5, v11, v15}, Landroid/view/View;->setPadding(IIII)V

    const/16 v11, 0xa

    aget-object v4, v17, v11

    invoke-virtual {v2, v4}, Landroid/view/View;->setContentDescription(Ljava/lang/CharSequence;)V

    invoke-virtual {v2, v9}, Landroid/view/View;->setImportantForAccessibility(I)V

    invoke-virtual {v2, v9}, Landroid/view/View;->setFocusable(Z)V

    invoke-virtual {v2, v9}, Landroid/view/View;->setClickable(Z)V

    new-instance v4, Landroid/graphics/drawable/RippleDrawable;

    const v5, 0x20808080

    invoke-static {v5}, Landroid/content/res/ColorStateList;->valueOf(I)Landroid/content/res/ColorStateList;

    move-result-object v5

    const/4 v15, -0x1

    const/16 v13, 0x18

    invoke-virtual {v6, v15, v13, v10}, Lio/avm/r7/k;->g(IIZ)Landroid/graphics/drawable/GradientDrawable;

    move-result-object v14

    const/4 v13, 0x0

    invoke-direct {v4, v5, v13, v14}, Landroid/graphics/drawable/RippleDrawable;-><init>(Landroid/content/res/ColorStateList;Landroid/graphics/drawable/Drawable;Landroid/graphics/drawable/Drawable;)V

    invoke-virtual {v2, v4}, Landroid/view/View;->setBackground(Landroid/graphics/drawable/Drawable;)V

    new-instance v4, Lio/avm/r7/g;

    const/4 v5, 0x0

    invoke-direct {v4, v6, v5}, Lio/avm/r7/g;-><init>(Lio/avm/r7/k;I)V

    invoke-virtual {v2, v4}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V

    new-instance v4, Landroid/widget/FrameLayout$LayoutParams;

    invoke-virtual {v6, v3}, Lio/avm/r7/k;->b(I)I

    move-result v5

    invoke-virtual {v6, v3}, Lio/avm/r7/k;->b(I)I

    move-result v14

    const/16 v13, 0x15

    invoke-direct {v4, v5, v14, v13}, Landroid/widget/FrameLayout$LayoutParams;-><init>(III)V

    invoke-virtual {v6, v11}, Lio/avm/r7/k;->b(I)I

    move-result v5

    neg-int v5, v5

    iput v5, v4, Landroid/widget/FrameLayout$LayoutParams;->rightMargin:I

    invoke-virtual {v1, v2, v4}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    new-instance v2, Landroid/widget/LinearLayout$LayoutParams;

    invoke-virtual {v6, v3}, Lio/avm/r7/k;->b(I)I

    move-result v4

    invoke-direct {v2, v15, v4}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    invoke-virtual {v12, v1, v2}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    const/16 v13, 0x8

    invoke-virtual {v6, v12, v13}, Lio/avm/r7/k;->h(Lio/avm/r7/f;I)V

    const/4 v1, 0x6

    iget v2, v6, Lio/avm/r7/k;->i:I

    const/4 v4, 0x3

    const/16 v5, 0xe

    const/16 v11, 0x10

    const/high16 v13, 0x3f800000    # 1.0f

    if-eqz v7, :cond_d

    invoke-virtual/range {p0 .. p0}, Lio/avm/r7/k;->f()Landroid/widget/LinearLayout;

    move-result-object v0

    const/16 v3, 0x28

    invoke-virtual {v6, v9, v3, v2}, Lio/avm/r7/k;->d(III)Landroid/widget/ImageView;

    move-result-object v2

    invoke-virtual {v0, v2}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    aget-object v1, v17, v1

    iget v2, v6, Lio/avm/r7/k;->c:I

    const/16 v3, 0x16

    invoke-virtual {v6, v1, v3, v2, v9}, Lio/avm/r7/k;->i(Ljava/lang/String;IIZ)Landroid/widget/TextView;

    move-result-object v1

    new-instance v2, Landroid/widget/LinearLayout$LayoutParams;

    const/4 v3, -0x2

    invoke-direct {v2, v10, v3, v13}, Landroid/widget/LinearLayout$LayoutParams;-><init>(IIF)V

    invoke-virtual {v6, v5}, Lio/avm/r7/k;->b(I)I

    move-result v3

    invoke-virtual {v2, v3}, Landroid/view/ViewGroup$MarginLayoutParams;->setMarginStart(I)V

    invoke-virtual {v0, v1, v2}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    invoke-virtual {v12, v0}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    const/16 v0, 0x12

    invoke-virtual {v6, v12, v0}, Lio/avm/r7/k;->h(Lio/avm/r7/f;I)V

    const/4 v0, 0x7

    aget-object v0, v17, v0

    iget v1, v6, Lio/avm/r7/k;->d:I

    invoke-virtual {v6, v0, v11, v1, v10}, Lio/avm/r7/k;->i(Ljava/lang/String;IIZ)Landroid/widget/TextView;

    move-result-object v0

    invoke-virtual {v6, v4}, Lio/avm/r7/k;->b(I)I

    move-result v1

    int-to-float v1, v1

    invoke-virtual {v0, v1, v13}, Landroid/widget/TextView;->setLineSpacing(FF)V

    invoke-virtual {v12, v0}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    const/16 v0, 0x14

    const/4 v2, 0x3

    const/4 v11, 0x2

    goto/16 :goto_10

    :cond_d
    new-instance v4, Landroid/widget/LinearLayout;

    invoke-direct {v4, v8}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V

    iget-boolean v14, v6, Lio/avm/r7/k;->j:Z

    xor-int/2addr v14, v9

    invoke-virtual {v4, v14}, Landroid/widget/LinearLayout;->setOrientation(I)V

    invoke-virtual {v4, v11}, Landroid/widget/LinearLayout;->setGravity(I)V

    invoke-virtual/range {p0 .. p0}, Lio/avm/r7/k;->f()Landroid/widget/LinearLayout;

    move-result-object v14

    invoke-virtual {v6, v9, v3, v2}, Lio/avm/r7/k;->d(III)Landroid/widget/ImageView;

    move-result-object v2

    invoke-virtual {v14, v2}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    new-instance v2, Landroid/widget/LinearLayout;

    invoke-direct {v2, v8}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V

    invoke-virtual {v2, v9}, Landroid/widget/LinearLayout;->setOrientation(I)V

    aget-object v3, v17, v10

    iget-boolean v5, v6, Lio/avm/r7/k;->j:Z

    if-eqz v5, :cond_e

    const/16 v5, 0x16

    goto :goto_b

    :cond_e
    const/16 v5, 0x14

    :goto_b
    iget v11, v6, Lio/avm/r7/k;->c:I

    invoke-virtual {v6, v3, v5, v11, v9}, Lio/avm/r7/k;->i(Ljava/lang/String;IIZ)Landroid/widget/TextView;

    move-result-object v3

    invoke-virtual {v2, v3}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    const/16 v3, 0x1b

    invoke-static {v3}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v3

    invoke-virtual {v0, v3}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v3

    iget v5, v6, Lio/avm/r7/k;->c:I

    const/16 v11, 0x12

    invoke-virtual {v6, v3, v11, v5, v10}, Lio/avm/r7/k;->i(Ljava/lang/String;IIZ)Landroid/widget/TextView;

    move-result-object v3

    invoke-virtual {v3, v9}, Landroid/widget/TextView;->setSingleLine(Z)V

    invoke-virtual {v3, v9}, Landroid/widget/TextView;->setMaxLines(I)V

    sget-object v5, Landroid/text/TextUtils$TruncateAt;->END:Landroid/text/TextUtils$TruncateAt;

    invoke-virtual {v3, v5}, Landroid/widget/TextView;->setEllipsize(Landroid/text/TextUtils$TruncateAt;)V

    invoke-virtual {v6, v1}, Lio/avm/r7/k;->b(I)I

    move-result v1

    invoke-virtual {v3, v10, v1, v10, v10}, Landroid/widget/TextView;->setPadding(IIII)V

    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    const/4 v5, -0x2

    invoke-direct {v1, v15, v5}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    invoke-virtual {v2, v3, v1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    invoke-direct {v1, v10, v5, v13}, Landroid/widget/LinearLayout$LayoutParams;-><init>(IIF)V

    const/16 v3, 0x10

    invoke-virtual {v6, v3}, Lio/avm/r7/k;->b(I)I

    move-result v11

    invoke-virtual {v1, v11}, Landroid/view/ViewGroup$MarginLayoutParams;->setMarginStart(I)V

    invoke-virtual {v14, v2, v1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    iget-boolean v1, v6, Lio/avm/r7/k;->j:Z

    if-eqz v1, :cond_f

    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    invoke-direct {v1, v10, v5, v13}, Landroid/widget/LinearLayout$LayoutParams;-><init>(IIF)V

    :goto_c
    invoke-virtual {v4, v14, v1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    goto :goto_d

    :cond_f
    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    invoke-direct {v1, v15, v5}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    goto :goto_c

    :goto_d
    invoke-virtual/range {p0 .. p0}, Lio/avm/r7/k;->f()Landroid/widget/LinearLayout;

    move-result-object v1

    const/16 v2, 0x10

    invoke-virtual {v6, v2}, Lio/avm/r7/k;->b(I)I

    move-result v3

    const/16 v5, 0xe

    invoke-virtual {v6, v5}, Lio/avm/r7/k;->b(I)I

    move-result v11

    invoke-virtual {v6, v2}, Lio/avm/r7/k;->b(I)I

    move-result v14

    invoke-virtual {v6, v5}, Lio/avm/r7/k;->b(I)I

    move-result v2

    invoke-virtual {v1, v3, v11, v14, v2}, Landroid/view/View;->setPadding(IIII)V

    const/16 v2, 0xc

    invoke-virtual {v6, v10, v2, v9}, Lio/avm/r7/k;->g(IIZ)Landroid/graphics/drawable/GradientDrawable;

    move-result-object v3

    invoke-virtual {v1, v3}, Landroid/view/View;->setBackground(Landroid/graphics/drawable/Drawable;)V

    invoke-virtual {v1, v10}, Landroid/view/View;->setLayoutDirection(I)V

    const/4 v11, 0x2

    aget-object v2, v17, v11

    move-object/from16 v3, p1

    invoke-virtual {v6, v2, v3}, Lio/avm/r7/k;->j(Ljava/lang/String;Ljava/lang/String;)Landroid/widget/LinearLayout;

    move-result-object v2

    new-instance v3, Landroid/widget/LinearLayout$LayoutParams;

    const/4 v5, -0x2

    invoke-direct {v3, v10, v5, v13}, Landroid/widget/LinearLayout$LayoutParams;-><init>(IIF)V

    invoke-virtual {v1, v2, v3}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    iget v2, v6, Lio/avm/r7/k;->d:I

    const/16 v3, 0x18

    invoke-virtual {v6, v11, v3, v2}, Lio/avm/r7/k;->d(III)Landroid/widget/ImageView;

    move-result-object v2

    new-instance v5, Landroid/widget/LinearLayout$LayoutParams;

    invoke-virtual {v6, v3}, Lio/avm/r7/k;->b(I)I

    move-result v14

    invoke-virtual {v6, v3}, Lio/avm/r7/k;->b(I)I

    move-result v3

    invoke-direct {v5, v14, v3}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    const/16 v3, 0xc

    invoke-virtual {v6, v3}, Lio/avm/r7/k;->b(I)I

    move-result v14

    invoke-virtual {v6, v3}, Lio/avm/r7/k;->b(I)I

    move-result v15

    invoke-virtual {v5, v14, v10, v15, v10}, Landroid/view/ViewGroup$MarginLayoutParams;->setMargins(IIII)V

    invoke-virtual {v1, v2, v5}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    const/4 v2, 0x3

    aget-object v3, v17, v2

    invoke-static {v11}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object v5

    invoke-virtual {v0, v5}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0

    invoke-virtual {v6, v3, v0}, Lio/avm/r7/k;->j(Ljava/lang/String;Ljava/lang/String;)Landroid/widget/LinearLayout;

    move-result-object v0

    new-instance v3, Landroid/widget/LinearLayout$LayoutParams;

    const/4 v5, -0x2

    invoke-direct {v3, v10, v5, v13}, Landroid/widget/LinearLayout$LayoutParams;-><init>(IIF)V

    invoke-virtual {v1, v0, v3}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    new-instance v0, Landroid/widget/LinearLayout$LayoutParams;

    iget-boolean v3, v6, Lio/avm/r7/k;->j:Z

    if-eqz v3, :cond_10

    const/16 v3, 0x11e

    invoke-virtual {v6, v3}, Lio/avm/r7/k;->b(I)I

    move-result v3

    goto :goto_e

    :cond_10
    const/4 v3, -0x1

    :goto_e
    invoke-direct {v0, v3, v5}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    iget-boolean v3, v6, Lio/avm/r7/k;->j:Z

    if-eqz v3, :cond_11

    const/16 v3, 0x16

    invoke-virtual {v6, v3}, Lio/avm/r7/k;->b(I)I

    move-result v5

    invoke-virtual {v0, v5}, Landroid/view/ViewGroup$MarginLayoutParams;->setMarginStart(I)V

    goto :goto_f

    :cond_11
    const/16 v3, 0x16

    invoke-virtual {v6, v3}, Lio/avm/r7/k;->b(I)I

    move-result v5

    iput v5, v0, Landroid/widget/LinearLayout$LayoutParams;->topMargin:I

    :goto_f
    invoke-virtual {v4, v1, v0}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    invoke-virtual {v12, v4}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    const/16 v0, 0x14

    :goto_10
    invoke-virtual {v6, v12, v0}, Lio/avm/r7/k;->h(Lio/avm/r7/f;I)V

    new-instance v0, Landroid/view/View;

    invoke-direct {v0, v8}, Landroid/view/View;-><init>(Landroid/content/Context;)V

    iget v1, v6, Lio/avm/r7/k;->e:I

    invoke-virtual {v0, v1}, Landroid/view/View;->setBackgroundColor(I)V

    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    invoke-virtual {v6, v9}, Lio/avm/r7/k;->b(I)I

    move-result v3

    const/4 v4, -0x1

    invoke-direct {v1, v4, v3}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    invoke-virtual {v12, v0, v1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    const/16 v0, 0x10

    invoke-virtual {v6, v12, v0}, Lio/avm/r7/k;->h(Lio/avm/r7/f;I)V

    new-instance v14, Landroid/widget/LinearLayout;

    invoke-direct {v14, v8}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V

    iget-boolean v0, v6, Lio/avm/r7/k;->j:Z

    xor-int/2addr v0, v9

    invoke-virtual {v14, v0}, Landroid/widget/LinearLayout;->setOrientation(I)V

    const/4 v15, 0x4

    if-eqz v7, :cond_12

    const/16 v0, 0x9

    aget-object v0, v17, v0

    :goto_11
    move-object v1, v0

    goto :goto_12

    :cond_12
    aget-object v0, v17, v15

    goto :goto_11

    :goto_12
    if-eqz v7, :cond_13

    const/4 v3, 0x0

    goto :goto_13

    :cond_13
    const/4 v3, 0x3

    :goto_13
    new-instance v5, Lio/avm/r7/h;

    const/4 v0, 0x0

    invoke-direct {v5, v6, v7, v0}, Lio/avm/r7/h;-><init>(Lio/avm/r7/k;ZI)V

    const/4 v2, 0x1

    const/4 v4, 0x0

    move-object/from16 v0, p0

    const/16 v16, 0x5

    invoke-virtual/range {v0 .. v5}, Lio/avm/r7/k;->a(Ljava/lang/String;ZIZLandroid/view/View$OnClickListener;)Landroid/widget/FrameLayout;

    move-result-object v5

    if-eqz v7, :cond_14

    const/16 v0, 0x8

    aget-object v0, v17, v0

    :goto_14
    move-object v1, v0

    goto :goto_15

    :cond_14
    aget-object v0, v17, v16

    goto :goto_14

    :goto_15
    if-eqz v7, :cond_16

    iget-boolean v0, v6, Lio/avm/r7/k;->k:Z

    if-eqz v0, :cond_15

    const/4 v3, 0x2

    goto :goto_16

    :cond_15
    const/4 v3, 0x4

    goto :goto_16

    :cond_16
    const/4 v3, 0x0

    :goto_16
    new-instance v11, Lio/avm/r7/h;

    const/4 v0, 0x1

    invoke-direct {v11, v6, v7, v0}, Lio/avm/r7/h;-><init>(Lio/avm/r7/k;ZI)V

    const/4 v2, 0x0

    const/4 v4, 0x1

    move-object/from16 v0, p0

    move-object v15, v5

    move-object v5, v11

    invoke-virtual/range {v0 .. v5}, Lio/avm/r7/k;->a(Ljava/lang/String;ZIZLandroid/view/View$OnClickListener;)Landroid/widget/FrameLayout;

    move-result-object v11

    if-eqz v7, :cond_17

    const/4 v0, 0x0

    goto :goto_17

    :cond_17
    aget-object v1, v17, v9

    new-instance v5, Lio/avm/r7/g;

    const/4 v0, 0x1

    invoke-direct {v5, v6, v0}, Lio/avm/r7/g;-><init>(Lio/avm/r7/k;I)V

    const/4 v3, 0x0

    const/4 v4, 0x0

    const/4 v2, 0x0

    move-object/from16 v0, p0

    invoke-virtual/range {v0 .. v5}, Lio/avm/r7/k;->a(Ljava/lang/String;ZIZLandroid/view/View$OnClickListener;)Landroid/widget/FrameLayout;

    move-result-object v0

    :goto_17
    iget-boolean v1, v6, Lio/avm/r7/k;->j:Z

    if-eqz v1, :cond_19

    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    const/4 v2, -0x2

    invoke-direct {v1, v10, v2, v13}, Landroid/widget/LinearLayout$LayoutParams;-><init>(IIF)V

    const/16 v3, 0xc

    invoke-virtual {v6, v3}, Lio/avm/r7/k;->b(I)I

    move-result v4

    invoke-virtual {v1, v4}, Landroid/view/ViewGroup$MarginLayoutParams;->setMarginEnd(I)V

    invoke-virtual {v14, v11, v1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    if-eqz v0, :cond_18

    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    invoke-direct {v1, v10, v2, v13}, Landroid/widget/LinearLayout$LayoutParams;-><init>(IIF)V

    invoke-virtual {v6, v3}, Lio/avm/r7/k;->b(I)I

    move-result v3

    invoke-virtual {v1, v3}, Landroid/view/ViewGroup$MarginLayoutParams;->setMarginEnd(I)V

    invoke-virtual {v14, v0, v1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    :cond_18
    new-instance v0, Landroid/widget/LinearLayout$LayoutParams;

    const v1, 0x3fb33333    # 1.4f

    invoke-direct {v0, v10, v2, v1}, Landroid/widget/LinearLayout$LayoutParams;-><init>(IIF)V

    invoke-virtual {v14, v15, v0}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    goto :goto_19

    :cond_19
    const/4 v2, -0x2

    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    const/4 v3, -0x1

    invoke-direct {v1, v3, v2}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    invoke-virtual {v14, v15, v1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    if-eqz v0, :cond_1a

    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    invoke-direct {v1, v3, v2}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    const/16 v4, 0xa

    invoke-virtual {v6, v4}, Lio/avm/r7/k;->b(I)I

    move-result v5

    iput v5, v1, Landroid/widget/LinearLayout$LayoutParams;->topMargin:I

    invoke-virtual {v14, v0, v1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    goto :goto_18

    :cond_1a
    const/16 v4, 0xa

    :goto_18
    new-instance v0, Landroid/widget/LinearLayout$LayoutParams;

    invoke-direct {v0, v3, v2}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    invoke-virtual {v6, v4}, Lio/avm/r7/k;->b(I)I

    move-result v1

    iput v1, v0, Landroid/widget/LinearLayout$LayoutParams;->topMargin:I

    invoke-virtual {v14, v11, v0}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    :goto_19
    invoke-virtual {v12, v14}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    new-instance v0, Lio/avm/r7/i;

    invoke-direct {v0, v6, v8}, Lio/avm/r7/i;-><init>(Lio/avm/r7/k;Landroid/content/Context;)V

    invoke-virtual {v0, v10}, Landroid/widget/ScrollView;->setFillViewport(Z)V

    invoke-virtual {v0, v10}, Landroid/view/View;->setVerticalScrollBarEnabled(Z)V

    iget v1, v6, Lio/avm/r7/k;->f:I

    const/16 v2, 0x16

    invoke-virtual {v6, v1, v2, v10}, Lio/avm/r7/k;->g(IIZ)Landroid/graphics/drawable/GradientDrawable;

    move-result-object v1

    invoke-virtual {v0, v1}, Landroid/view/View;->setBackground(Landroid/graphics/drawable/Drawable;)V

    invoke-virtual {v0, v9}, Landroid/view/View;->setClipToOutline(Z)V

    new-instance v1, Landroid/widget/FrameLayout$LayoutParams;

    const/4 v2, -0x2

    const/4 v3, -0x1

    invoke-direct {v1, v3, v2}, Landroid/widget/FrameLayout$LayoutParams;-><init>(II)V

    invoke-virtual {v0, v12, v1}, Landroid/widget/ScrollView;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    invoke-virtual {v6, v0}, Landroid/app/Dialog;->setContentView(Landroid/view/View;)V

    invoke-virtual/range {p0 .. p0}, Lio/avm/r7/k;->c()V

    return-void
.end method

.method public final f()Landroid/widget/LinearLayout;
    .locals 2

    .line 1
    new-instance v0, Landroid/widget/LinearLayout;

    .line 2
    .line 3
    iget-object v1, p0, Lio/avm/r7/k;->a:Landroid/app/Activity;

    .line 4
    .line 5
    invoke-direct {v0, v1}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V

    .line 6
    .line 7
    .line 8
    const/4 v1, 0x0

    .line 9
    invoke-virtual {v0, v1}, Landroid/widget/LinearLayout;->setOrientation(I)V

    .line 10
    .line 11
    .line 12
    const/16 v1, 0x10

    .line 13
    .line 14
    invoke-virtual {v0, v1}, Landroid/widget/LinearLayout;->setGravity(I)V

    .line 15
    .line 16
    .line 17
    return-object v0
.end method

.method public final g(IIZ)Landroid/graphics/drawable/GradientDrawable;
    .locals 1

    .line 1
    new-instance v0, Landroid/graphics/drawable/GradientDrawable;

    invoke-direct {v0}, Landroid/graphics/drawable/GradientDrawable;-><init>()V

    invoke-virtual {v0, p1}, Landroid/graphics/drawable/GradientDrawable;->setColor(I)V

    invoke-virtual {p0, p2}, Lio/avm/r7/k;->b(I)I

    move-result p1

    int-to-float p1, p1

    invoke-virtual {v0, p1}, Landroid/graphics/drawable/GradientDrawable;->setCornerRadius(F)V

    if-eqz p3, :cond_0

    const/4 p1, 0x1

    invoke-virtual {p0, p1}, Lio/avm/r7/k;->b(I)I

    move-result p1

    iget p2, p0, Lio/avm/r7/k;->e:I

    invoke-virtual {v0, p1, p2}, Landroid/graphics/drawable/GradientDrawable;->setStroke(II)V

    :cond_0
    return-object v0
.end method

.method public final h(Lio/avm/r7/f;I)V
    .locals 3

    .line 1
    new-instance v0, Landroid/view/View;

    .line 2
    .line 3
    iget-object v1, p0, Lio/avm/r7/k;->a:Landroid/app/Activity;

    .line 4
    .line 5
    invoke-direct {v0, v1}, Landroid/view/View;-><init>(Landroid/content/Context;)V

    .line 6
    .line 7
    .line 8
    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    .line 9
    .line 10
    const/4 v2, 0x1

    .line 11
    invoke-virtual {p0, p2}, Lio/avm/r7/k;->b(I)I

    .line 12
    .line 13
    .line 14
    move-result p2

    .line 15
    invoke-direct {v1, v2, p2}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    .line 16
    .line 17
    .line 18
    invoke-virtual {p1, v0, v1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    .line 19
    .line 20
    .line 21
    return-void
.end method

.method public final i(Ljava/lang/String;IIZ)Landroid/widget/TextView;
    .locals 2

    .line 1
    new-instance v0, Landroid/widget/TextView;

    iget-object v1, p0, Lio/avm/r7/k;->a:Landroid/app/Activity;

    invoke-direct {v0, v1}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V

    invoke-virtual {v0, p1}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    int-to-float p1, p2

    invoke-virtual {v0, p1}, Landroid/widget/TextView;->setTextSize(F)V

    invoke-virtual {v0, p3}, Landroid/widget/TextView;->setTextColor(I)V

    const/4 p1, 0x0

    invoke-virtual {v0, p1}, Landroid/widget/TextView;->setIncludeFontPadding(Z)V

    const/16 p1, 0x1d

    invoke-static {p1}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    move-result-object p1

    invoke-static {p1, p4}, Landroid/graphics/Typeface;->create(Ljava/lang/String;I)Landroid/graphics/Typeface;

    move-result-object p1

    invoke-virtual {v0, p1}, Landroid/widget/TextView;->setTypeface(Landroid/graphics/Typeface;)V

    return-object v0
.end method

.method public final j(Ljava/lang/String;Ljava/lang/String;)Landroid/widget/LinearLayout;
    .locals 5

    .line 1
    new-instance v0, Landroid/widget/LinearLayout;

    .line 2
    .line 3
    iget-object v1, p0, Lio/avm/r7/k;->a:Landroid/app/Activity;

    .line 4
    .line 5
    invoke-direct {v0, v1}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V

    .line 6
    .line 7
    .line 8
    const/4 v1, 0x1

    .line 9
    invoke-virtual {v0, v1}, Landroid/widget/LinearLayout;->setOrientation(I)V

    .line 10
    .line 11
    .line 12
    iget v2, p0, Lio/avm/r7/k;->d:I

    .line 13
    .line 14
    const/16 v3, 0xc

    .line 15
    .line 16
    const/4 v4, 0x0

    .line 17
    invoke-virtual {p0, p1, v3, v2, v4}, Lio/avm/r7/k;->i(Ljava/lang/String;IIZ)Landroid/widget/TextView;

    .line 18
    .line 19
    .line 20
    move-result-object p1

    .line 21
    const/16 v2, 0x11

    .line 22
    .line 23
    invoke-virtual {p1, v2}, Landroid/widget/TextView;->setGravity(I)V

    .line 24
    .line 25
    .line 26
    invoke-virtual {v0, p1}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    .line 27
    .line 28
    .line 29
    const/16 p1, 0x18

    .line 30
    .line 31
    iget v3, p0, Lio/avm/r7/k;->c:I

    .line 32
    .line 33
    invoke-virtual {p0, p2, p1, v3, v1}, Lio/avm/r7/k;->i(Ljava/lang/String;IIZ)Landroid/widget/TextView;

    .line 34
    .line 35
    .line 36
    move-result-object p1

    .line 37
    invoke-virtual {p1, v2}, Landroid/widget/TextView;->setGravity(I)V

    .line 38
    .line 39
    .line 40
    invoke-virtual {p1, v1}, Landroid/widget/TextView;->setSingleLine(Z)V

    .line 41
    .line 42
    .line 43
    sget-object p2, Landroid/text/TextUtils$TruncateAt;->END:Landroid/text/TextUtils$TruncateAt;

    .line 44
    .line 45
    invoke-virtual {p1, p2}, Landroid/widget/TextView;->setEllipsize(Landroid/text/TextUtils$TruncateAt;)V

    .line 46
    .line 47
    .line 48
    const/4 p2, 0x6

    .line 49
    invoke-virtual {p0, p2}, Lio/avm/r7/k;->b(I)I

    .line 50
    .line 51
    .line 52
    move-result p2

    .line 53
    invoke-virtual {p1, v4, p2, v4, v4}, Landroid/widget/TextView;->setPadding(IIII)V

    .line 54
    .line 55
    .line 56
    new-instance p2, Landroid/widget/LinearLayout$LayoutParams;

    .line 57
    .line 58
    const/4 v1, -0x1

    .line 59
    const/4 v2, -0x2

    .line 60
    invoke-direct {p2, v1, v2}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    .line 61
    .line 62
    .line 63
    invoke-virtual {v0, p1, p2}, Landroid/view/ViewGroup;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    .line 64
    .line 65
    .line 66
    return-object v0
.end method

.method public final onBackPressed()V
    .locals 2

    .line 1
    iget-object v0, p0, Lio/avm/r7/k;->b:Lio/avm/r7/c;

    .line 2
    .line 3
    iget-boolean v1, v0, Lio/avm/r7/c;->j:Z

    .line 4
    .line 5
    if-eqz v1, :cond_0

    .line 6
    .line 7
    const/4 v1, 0x0

    .line 8
    invoke-virtual {v0, v1}, Lio/avm/r7/c;->d(Z)V

    .line 9
    .line 10
    .line 11
    goto :goto_0

    .line 12
    :cond_0
    invoke-virtual {v0}, Lio/avm/r7/c;->f()V

    .line 13
    .line 14
    .line 15
    :goto_0
    return-void
.end method
