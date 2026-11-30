.class public final Lcom/gameloft/glf/GL2JNIView;
.super Landroid/view/SurfaceView;
.source "GL2JNIView.java"

# interfaces
.implements Landroid/view/SurfaceHolder$Callback;


# static fields
.field private static final EGL_COVERAGE_BUFFERS_NV:I = 0x30e0

.field private static final EGL_COVERAGE_SAMPLES_NV:I = 0x30e1

.field private static final TAG:Ljava/lang/String; = "GLF"

.field private static final TOUCH_DOWN:I = 0x1

.field private static final TOUCH_MOVE:I = 0x2

.field private static final TOUCH_UP:I


# instance fields
.field private mConfig:Landroid/opengl/EGLConfig;

.field private volatile mContexts:[Landroid/opengl/EGLContext;

.field private volatile mDisplay:Landroid/opengl/EGLDisplay;

.field private final mEvents:Ljava/util/concurrent/ConcurrentLinkedQueue;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/concurrent/ConcurrentLinkedQueue<",
            "Ljava/lang/Runnable;",
            ">;"
        }
    .end annotation
.end field

.field private final mFps:I

.field private final mFramePeriod:J

.field private mHeight:I

.field private mHolder:Landroid/view/SurfaceHolder;

.field private final mLock:Ljava/lang/Object;

.field private mNextFrame:J

.field private mPaused:Z

.field private mQuit:Z

.field private mSizeChanged:Z

.field private volatile mSurfaces:[Landroid/opengl/EGLSurface;

.field private mSwapFailed:Z

.field private final mTouches:Ljava/util/concurrent/ConcurrentLinkedQueue;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/concurrent/ConcurrentLinkedQueue<",
            "[I>;"
        }
    .end annotation
.end field

.field private mWidth:I

.field private mWindow:Landroid/opengl/EGLSurface;


# direct methods
.method public constructor <init>(Landroid/content/Context;)V
    .locals 4

    .line 71
    invoke-direct {p0, p1}, Landroid/view/SurfaceView;-><init>(Landroid/content/Context;)V

    .line 46
    new-instance p1, Ljava/lang/Object;

    invoke-direct {p1}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    .line 52
    new-instance p1, Ljava/util/concurrent/ConcurrentLinkedQueue;

    invoke-direct {p1}, Ljava/util/concurrent/ConcurrentLinkedQueue;-><init>()V

    iput-object p1, p0, Lcom/gameloft/glf/GL2JNIView;->mTouches:Ljava/util/concurrent/ConcurrentLinkedQueue;

    .line 53
    new-instance p1, Ljava/util/concurrent/ConcurrentLinkedQueue;

    invoke-direct {p1}, Ljava/util/concurrent/ConcurrentLinkedQueue;-><init>()V

    iput-object p1, p0, Lcom/gameloft/glf/GL2JNIView;->mEvents:Ljava/util/concurrent/ConcurrentLinkedQueue;

    .line 64
    sget-object p1, Landroid/opengl/EGL14;->EGL_NO_DISPLAY:Landroid/opengl/EGLDisplay;

    iput-object p1, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    .line 66
    sget-object p1, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    iput-object p1, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    .line 72
    const/4 p1, 0x1

    invoke-virtual {p0, p1}, Lcom/gameloft/glf/GL2JNIView;->setFocusable(Z)V

    .line 73
    invoke-virtual {p0, p1}, Lcom/gameloft/glf/GL2JNIView;->setFocusableInTouchMode(Z)V

    .line 74
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIView;->getHolder()Landroid/view/SurfaceHolder;

    move-result-object p1

    invoke-interface {p1, p0}, Landroid/view/SurfaceHolder;->addCallback(Landroid/view/SurfaceHolder$Callback;)V

    .line 75
    nop

    .line 77
    const/16 p1, 0x3c

    :try_start_0
    const-string v0, "debug.mc4.fps"

    invoke-static {v0}, Lcom/gameloft/glf/GL2JNIView;->prop(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0

    .line 78
    invoke-virtual {v0}, Ljava/lang/String;->isEmpty()Z

    move-result v1

    if-nez v1, :cond_0

    invoke-virtual {v0}, Ljava/lang/String;->trim()Ljava/lang/String;

    move-result-object v0

    invoke-static {v0}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I

    move-result v0

    const/4 v1, 0x0

    invoke-static {v1, v0}, Ljava/lang/Math;->max(II)I

    move-result p1
    :try_end_0
    .catch Ljava/lang/NumberFormatException; {:try_start_0 .. :try_end_0} :catch_0

    .line 81
    :cond_0
    goto :goto_0

    .line 79
    :catch_0
    move-exception v0

    .line 82
    :goto_0
    iput p1, p0, Lcom/gameloft/glf/GL2JNIView;->mFps:I

    .line 83
    if-lez p1, :cond_1

    const-wide/32 v0, 0x3b9aca00

    int-to-long v2, p1

    div-long/2addr v0, v2

    goto :goto_1

    :cond_1
    const-wide/16 v0, 0x0

    :goto_1
    iput-wide v0, p0, Lcom/gameloft/glf/GL2JNIView;->mFramePeriod:J

    .line 84
    if-lez p1, :cond_2

    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "limite fps: "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p1

    goto :goto_2

    :cond_2
    const-string p1, "limite fps: nessuno (debug.mc4.fps 0)"

    :goto_2
    const-string v0, "GLF"

    invoke-static {v0, p1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    .line 85
    new-instance p1, Ljava/lang/Thread;

    new-instance v0, Lcom/gameloft/glf/GL2JNIView$1;

    invoke-direct {v0, p0}, Lcom/gameloft/glf/GL2JNIView$1;-><init>(Lcom/gameloft/glf/GL2JNIView;)V

    const-string v1, "GLThread"

    invoke-direct {p1, v0, v1}, Ljava/lang/Thread;-><init>(Ljava/lang/Runnable;Ljava/lang/String;)V

    .line 90
    invoke-virtual {p1}, Ljava/lang/Thread;->start()V

    .line 91
    return-void
.end method

.method static synthetic access$000(Lcom/gameloft/glf/GL2JNIView;)V
    .locals 0

    .line 36
    invoke-direct {p0}, Lcom/gameloft/glf/GL2JNIView;->renderLoop()V

    return-void
.end method

.method private attr(Landroid/opengl/EGLConfig;I)I
    .locals 3

    .line 396
    const/4 v0, 0x1

    new-array v0, v0, [I

    .line 397
    iget-object v1, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    const/4 v2, 0x0

    invoke-static {v1, p1, p2, v0, v2}, Landroid/opengl/EGL14;->eglGetConfigAttrib(Landroid/opengl/EGLDisplay;Landroid/opengl/EGLConfig;I[II)Z

    move-result p1

    if-eqz p1, :cond_0

    aget p1, v0, v2

    goto :goto_0

    :cond_0
    const/4 p1, -0x1

    :goto_0
    return p1
.end method

.method private chooseConfig()Landroid/opengl/EGLConfig;
    .locals 18

    .line 350
    nop

    .line 351
    sget v0, Lcom/gameloft/glf/GL2JNILib;->sColorBits:I

    const/16 v8, 0x8

    const/16 v10, 0x18

    if-ne v0, v10, :cond_0

    move v11, v8

    move v12, v11

    move v13, v12

    const/4 v14, 0x0

    goto :goto_0

    .line 352
    :cond_0
    sget v0, Lcom/gameloft/glf/GL2JNILib;->sColorBits:I

    const/16 v1, 0x20

    if-ne v0, v1, :cond_1

    move v11, v8

    move v12, v11

    move v13, v12

    move v14, v13

    goto :goto_0

    :cond_1
    const/4 v0, 0x5

    const/4 v1, 0x6

    move v11, v0

    move v12, v11

    move v13, v1

    const/4 v14, 0x0

    .line 353
    :goto_0
    sget v15, Lcom/gameloft/glf/GL2JNILib;->sDepthBits:I

    sget v0, Lcom/gameloft/glf/GL2JNILib;->sStencilBits:I

    sget v1, Lcom/gameloft/glf/GL2JNILib;->sSamples:I

    .line 354
    nop

    .line 355
    const-string v2, "debug.mc4.color16"

    invoke-static {v2}, Lcom/gameloft/glf/GL2JNIView;->prop(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v2

    const-string v3, "1"

    invoke-virtual {v3, v2}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_3

    .line 356
    const-string v2, "debug.mc4.msaa"

    invoke-static {v2}, Lcom/gameloft/glf/GL2JNIView;->prop(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v2

    const-string v3, "0"

    invoke-virtual {v3, v2}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-eqz v2, :cond_2

    const/4 v7, 0x0

    goto :goto_1

    :cond_2
    const/4 v2, 0x4

    move v7, v2

    .line 357
    :goto_1
    invoke-static {v15, v10}, Ljava/lang/Math;->max(II)I

    move-result v5

    invoke-static {v0, v8}, Ljava/lang/Math;->max(II)I

    move-result v6

    move v2, v1

    const/16 v1, 0x8

    move v3, v2

    const/16 v2, 0x8

    move v4, v3

    const/16 v3, 0x8

    move/from16 v16, v4

    const/4 v4, 0x0

    move v9, v0

    move/from16 v17, v16

    move-object/from16 v0, p0

    invoke-direct/range {v0 .. v7}, Lcom/gameloft/glf/GL2JNIView;->findConfig(IIIIIII)Landroid/opengl/EGLConfig;

    move-result-object v1

    .line 358
    if-nez v1, :cond_4

    if-lez v7, :cond_4

    invoke-static {v15, v10}, Ljava/lang/Math;->max(II)I

    move-result v5

    invoke-static {v9, v8}, Ljava/lang/Math;->max(II)I

    move-result v6

    const/4 v7, 0x0

    const/16 v1, 0x8

    const/16 v2, 0x8

    const/16 v3, 0x8

    const/4 v4, 0x0

    move-object/from16 v0, p0

    invoke-direct/range {v0 .. v7}, Lcom/gameloft/glf/GL2JNIView;->findConfig(IIIIIII)Landroid/opengl/EGLConfig;

    move-result-object v1

    goto :goto_2

    .line 355
    :cond_3
    move v9, v0

    move/from16 v17, v1

    const/4 v1, 0x0

    .line 360
    :cond_4
    :goto_2
    const/4 v8, 0x1

    if-nez v1, :cond_6

    move/from16 v10, v17

    if-le v10, v8, :cond_5

    move v7, v10

    goto :goto_3

    :cond_5
    const/4 v7, 0x0

    :goto_3
    move-object/from16 v0, p0

    move v6, v9

    move v1, v11

    move v3, v12

    move v2, v13

    move v4, v14

    move v5, v15

    invoke-direct/range {v0 .. v7}, Lcom/gameloft/glf/GL2JNIView;->findConfig(IIIIIII)Landroid/opengl/EGLConfig;

    move-result-object v7

    move v0, v1

    move-object v1, v7

    goto :goto_4

    :cond_6
    move v6, v9

    move v0, v11

    move v3, v12

    move v2, v13

    move v4, v14

    move v5, v15

    move/from16 v10, v17

    .line 361
    :goto_4
    if-nez v1, :cond_7

    if-le v10, v8, :cond_7

    const/4 v7, 0x0

    move v1, v0

    move-object/from16 v0, p0

    invoke-direct/range {v0 .. v7}, Lcom/gameloft/glf/GL2JNIView;->findConfig(IIIIIII)Landroid/opengl/EGLConfig;

    move-result-object v1

    goto :goto_5

    :cond_7
    move-object/from16 v0, p0

    .line 362
    :goto_5
    if-eqz v1, :cond_8

    .line 363
    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V

    const-string v3, "config EGL della finestra: R"

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    const/16 v3, 0x3024

    invoke-direct {v0, v1, v3}, Lcom/gameloft/glf/GL2JNIView;->attr(Landroid/opengl/EGLConfig;I)I

    move-result v3

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v2

    const-string v3, "G"

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    const/16 v3, 0x3023

    invoke-direct {v0, v1, v3}, Lcom/gameloft/glf/GL2JNIView;->attr(Landroid/opengl/EGLConfig;I)I

    move-result v3

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v2

    const-string v3, "B"

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    .line 364
    const/16 v3, 0x3022

    invoke-direct {v0, v1, v3}, Lcom/gameloft/glf/GL2JNIView;->attr(Landroid/opengl/EGLConfig;I)I

    move-result v3

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v2

    const-string v3, "A"

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    const/16 v3, 0x3021

    invoke-direct {v0, v1, v3}, Lcom/gameloft/glf/GL2JNIView;->attr(Landroid/opengl/EGLConfig;I)I

    move-result v3

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v2

    const-string v3, " depth "

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    .line 365
    const/16 v3, 0x3025

    invoke-direct {v0, v1, v3}, Lcom/gameloft/glf/GL2JNIView;->attr(Landroid/opengl/EGLConfig;I)I

    move-result v3

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v2

    const-string v3, " stencil "

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    const/16 v3, 0x3026

    invoke-direct {v0, v1, v3}, Lcom/gameloft/glf/GL2JNIView;->attr(Landroid/opengl/EGLConfig;I)I

    move-result v3

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v2

    const-string v3, " samples "

    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    .line 366
    const/16 v3, 0x3031

    invoke-direct {v0, v1, v3}, Lcom/gameloft/glf/GL2JNIView;->attr(Landroid/opengl/EGLConfig;I)I

    move-result v0

    invoke-virtual {v2, v0}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v2, " (il motore chiedeva "

    invoke-virtual {v0, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    sget v2, Lcom/gameloft/glf/GL2JNILib;->sColorBits:I

    invoke-virtual {v0, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v2, " bit, depth "

    invoke-virtual {v0, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, v5}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v2, ", stencil "

    invoke-virtual {v0, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, v6}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v2, ", samples "

    invoke-virtual {v0, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, v10}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v2, ")"

    invoke-virtual {v0, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    .line 363
    const-string v2, "GLF"

    invoke-static {v2, v0}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    .line 369
    :cond_8
    return-object v1
.end method

.method private createContexts()Z
    .locals 13

    .line 295
    invoke-static {}, Lcom/gameloft/glf/GL2JNILib;->initGL()V

    .line 296
    invoke-static {}, Lcom/gameloft/glf/GL2JNILib;->InitViewSettings()V

    .line 297
    const/4 v0, 0x0

    invoke-static {v0}, Landroid/opengl/EGL14;->eglGetDisplay(I)Landroid/opengl/EGLDisplay;

    move-result-object v1

    iput-object v1, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    .line 298
    const/4 v1, 0x2

    new-array v2, v1, [I

    .line 299
    iget-object v3, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    const/4 v4, 0x1

    invoke-static {v3, v2, v0, v2, v4}, Landroid/opengl/EGL14;->eglInitialize(Landroid/opengl/EGLDisplay;[II[II)Z

    move-result v2

    if-nez v2, :cond_0

    return v0

    .line 300
    :cond_0
    invoke-direct {p0}, Lcom/gameloft/glf/GL2JNIView;->chooseConfig()Landroid/opengl/EGLConfig;

    move-result-object v2

    iput-object v2, p0, Lcom/gameloft/glf/GL2JNIView;->mConfig:Landroid/opengl/EGLConfig;

    .line 301
    iget-object v2, p0, Lcom/gameloft/glf/GL2JNIView;->mConfig:Landroid/opengl/EGLConfig;

    if-nez v2, :cond_1

    return v0

    .line 302
    :cond_1
    const/16 v2, 0x3098

    const/16 v3, 0x3038

    filled-new-array {v2, v1, v3}, [I

    move-result-object v1

    .line 303
    iget-object v2, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    iget-object v5, p0, Lcom/gameloft/glf/GL2JNIView;->mConfig:Landroid/opengl/EGLConfig;

    sget-object v6, Landroid/opengl/EGL14;->EGL_NO_CONTEXT:Landroid/opengl/EGLContext;

    invoke-static {v2, v5, v6, v1, v0}, Landroid/opengl/EGL14;->eglCreateContext(Landroid/opengl/EGLDisplay;Landroid/opengl/EGLConfig;Landroid/opengl/EGLContext;[II)Landroid/opengl/EGLContext;

    move-result-object v2

    .line 304
    if-eqz v2, :cond_a

    sget-object v5, Landroid/opengl/EGL14;->EGL_NO_CONTEXT:Landroid/opengl/EGLContext;

    if-ne v2, v5, :cond_2

    goto/16 :goto_5

    .line 306
    :cond_2
    invoke-static {}, Lcom/gameloft/glf/GL2JNILib;->getNumExtraContext()I

    move-result v5

    .line 307
    add-int/lit8 v6, v5, 0x1

    new-array v7, v6, [Landroid/opengl/EGLContext;

    .line 308
    new-array v6, v6, [Landroid/opengl/EGLSurface;

    .line 309
    aput-object v2, v7, v0

    .line 310
    sget-object v8, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    aput-object v8, v6, v0

    .line 311
    const/16 v8, 0x3057

    const/16 v9, 0x3056

    filled-new-array {v8, v4, v9, v4, v3}, [I

    move-result-object v3

    .line 312
    nop

    .line 313
    move v8, v0

    move v9, v8

    :goto_0
    if-ge v8, v5, :cond_8

    .line 314
    iget-object v10, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    iget-object v11, p0, Lcom/gameloft/glf/GL2JNIView;->mConfig:Landroid/opengl/EGLConfig;

    invoke-static {v10, v11, v3, v0}, Landroid/opengl/EGL14;->eglCreatePbufferSurface(Landroid/opengl/EGLDisplay;Landroid/opengl/EGLConfig;[II)Landroid/opengl/EGLSurface;

    move-result-object v10

    .line 315
    if-eqz v10, :cond_4

    sget-object v11, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    if-ne v10, v11, :cond_3

    goto :goto_1

    .line 316
    :cond_3
    iget-object v11, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    iget-object v12, p0, Lcom/gameloft/glf/GL2JNIView;->mConfig:Landroid/opengl/EGLConfig;

    invoke-static {v11, v12, v2, v1, v0}, Landroid/opengl/EGL14;->eglCreateContext(Landroid/opengl/EGLDisplay;Landroid/opengl/EGLConfig;Landroid/opengl/EGLContext;[II)Landroid/opengl/EGLContext;

    move-result-object v11

    goto :goto_2

    .line 315
    :cond_4
    :goto_1
    const/4 v11, 0x0

    .line 317
    :goto_2
    if-eqz v11, :cond_6

    sget-object v12, Landroid/opengl/EGL14;->EGL_NO_CONTEXT:Landroid/opengl/EGLContext;

    if-ne v11, v12, :cond_5

    goto :goto_3

    .line 321
    :cond_5
    add-int/lit8 v9, v9, 0x1

    .line 322
    aput-object v11, v7, v9

    .line 323
    aput-object v10, v6, v9

    goto :goto_4

    .line 318
    :cond_6
    :goto_3
    if-eqz v10, :cond_7

    sget-object v11, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    if-eq v10, v11, :cond_7

    iget-object v11, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    invoke-static {v11, v10}, Landroid/opengl/EGL14;->eglDestroySurface(Landroid/opengl/EGLDisplay;Landroid/opengl/EGLSurface;)Z

    .line 313
    :cond_7
    :goto_4
    add-int/lit8 v8, v8, 0x1

    goto :goto_0

    .line 325
    :cond_8
    if-eq v9, v5, :cond_9

    .line 326
    add-int/lit8 v1, v9, 0x1

    new-array v2, v1, [Landroid/opengl/EGLContext;

    .line 327
    new-array v3, v1, [Landroid/opengl/EGLSurface;

    .line 328
    invoke-static {v7, v0, v2, v0, v1}, Ljava/lang/System;->arraycopy(Ljava/lang/Object;ILjava/lang/Object;II)V

    .line 329
    invoke-static {v6, v0, v3, v0, v1}, Ljava/lang/System;->arraycopy(Ljava/lang/Object;ILjava/lang/Object;II)V

    .line 330
    nop

    .line 331
    nop

    .line 332
    invoke-static {v9}, Lcom/gameloft/glf/GL2JNILib;->setNumExtraContext(I)V

    move-object v7, v2

    move-object v6, v3

    .line 334
    :cond_9
    iput-object v6, p0, Lcom/gameloft/glf/GL2JNIView;->mSurfaces:[Landroid/opengl/EGLSurface;

    .line 335
    iput-object v7, p0, Lcom/gameloft/glf/GL2JNIView;->mContexts:[Landroid/opengl/EGLContext;

    .line 336
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "contesto GLES 2 principale + "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, v9}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, " extra ("

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    iget-object v1, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    const/16 v2, 0x3053

    invoke-static {v1, v2}, Landroid/opengl/EGL14;->eglQueryString(Landroid/opengl/EGLDisplay;I)Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, " "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    iget-object v1, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    .line 337
    const/16 v2, 0x3054

    invoke-static {v1, v2}, Landroid/opengl/EGL14;->eglQueryString(Landroid/opengl/EGLDisplay;I)Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, ")"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    .line 336
    const-string v1, "GLF"

    invoke-static {v1, v0}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    .line 338
    return v4

    .line 304
    :cond_a
    :goto_5
    return v0
.end method

.method private createWindow(Landroid/view/SurfaceHolder;)Z
    .locals 5

    .line 410
    const/16 v0, 0x3038

    filled-new-array {v0}, [I

    move-result-object v0

    .line 411
    iget-object v1, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    iget-object v2, p0, Lcom/gameloft/glf/GL2JNIView;->mConfig:Landroid/opengl/EGLConfig;

    invoke-interface {p1}, Landroid/view/SurfaceHolder;->getSurface()Landroid/view/Surface;

    move-result-object v3

    const/4 v4, 0x0

    invoke-static {v1, v2, v3, v0, v4}, Landroid/opengl/EGL14;->eglCreateWindowSurface(Landroid/opengl/EGLDisplay;Landroid/opengl/EGLConfig;Ljava/lang/Object;[II)Landroid/opengl/EGLSurface;

    move-result-object v0

    iput-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    .line 412
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    if-eqz v0, :cond_2

    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    sget-object v1, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    if-ne v0, v1, :cond_0

    goto :goto_1

    .line 416
    :cond_0
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mSurfaces:[Landroid/opengl/EGLSurface;

    iget-object v1, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    aput-object v1, v0, v4

    .line 419
    iget v0, p0, Lcom/gameloft/glf/GL2JNIView;->mFps:I

    if-lez v0, :cond_1

    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I

    const/16 v1, 0x1e

    if-lt v0, v1, :cond_1

    .line 421
    :try_start_0
    invoke-interface {p1}, Landroid/view/SurfaceHolder;->getSurface()Landroid/view/Surface;

    move-result-object p1

    iget v0, p0, Lcom/gameloft/glf/GL2JNIView;->mFps:I

    int-to-float v0, v0

    invoke-virtual {p1, v0, v4}, Landroid/view/Surface;->setFrameRate(FI)V
    :try_end_0
    .catch Ljava/lang/RuntimeException; {:try_start_0 .. :try_end_0} :catch_0

    .line 424
    goto :goto_0

    .line 422
    :catch_0
    move-exception p1

    .line 423
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "setFrameRate("

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    iget v1, p0, Lcom/gameloft/glf/GL2JNIView;->mFps:I

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v0

    const-string v1, "): "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/Object;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p1

    const-string v0, "GLF"

    invoke-static {v0, p1}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    .line 426
    :cond_1
    :goto_0
    iget-object p1, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    iget-object v1, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    iget-object v2, p0, Lcom/gameloft/glf/GL2JNIView;->mContexts:[Landroid/opengl/EGLContext;

    aget-object v2, v2, v4

    invoke-static {p1, v0, v1, v2}, Landroid/opengl/EGL14;->eglMakeCurrent(Landroid/opengl/EGLDisplay;Landroid/opengl/EGLSurface;Landroid/opengl/EGLSurface;Landroid/opengl/EGLContext;)Z

    move-result p1

    return p1

    .line 413
    :cond_2
    :goto_1
    sget-object p1, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    iput-object p1, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    .line 414
    return v4
.end method

.method private findConfig(IIIIIII)Landroid/opengl/EGLConfig;
    .locals 31

    .line 374
    nop

    .line 377
    const/4 v1, 0x1

    const/16 v22, 0x0

    if-lez p7, :cond_0

    move v14, v1

    goto :goto_0

    :cond_0
    move/from16 v14, v22

    :goto_0
    const/16 v20, 0x5

    const/16 v21, 0x3038

    move v2, v1

    const/16 v1, 0x3024

    const/16 v3, 0x3023

    const/16 v5, 0x3022

    const/16 v7, 0x3021

    const/16 v9, 0x3025

    const/16 v11, 0x3026

    const/16 v13, 0x3032

    const/16 v15, 0x3031

    const/16 v17, 0x3040

    const/16 v18, 0x4

    const/16 v19, 0x3033

    move/from16 v4, p2

    move/from16 v6, p3

    move/from16 v8, p4

    move/from16 v10, p5

    move/from16 v12, p6

    move/from16 v16, p7

    move v0, v2

    move/from16 v2, p1

    filled-new-array/range {v1 .. v21}, [I

    move-result-object v24

    .line 381
    move/from16 v1, v16

    const/16 v2, 0x40

    new-array v3, v2, [Landroid/opengl/EGLConfig;

    .line 382
    new-array v0, v0, [I

    .line 383
    move-object/from16 v4, p0

    iget-object v5, v4, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    const/16 v27, 0x0

    const/16 v30, 0x0

    const/16 v25, 0x0

    move-object/from16 v29, v0

    move/from16 v28, v2

    move-object/from16 v26, v3

    move-object/from16 v23, v5

    invoke-static/range {v23 .. v30}, Landroid/opengl/EGL14;->eglChooseConfig(Landroid/opengl/EGLDisplay;[II[Landroid/opengl/EGLConfig;II[II)Z

    move-result v0

    const/4 v2, 0x0

    if-nez v0, :cond_1

    return-object v2

    .line 385
    :cond_1
    move/from16 v0, v22

    :goto_1
    aget v3, v29, v22

    if-ge v0, v3, :cond_6

    .line 386
    aget-object v3, v26, v0

    .line 387
    const/16 v5, 0x3024

    invoke-direct {v4, v3, v5}, Lcom/gameloft/glf/GL2JNIView;->attr(Landroid/opengl/EGLConfig;I)I

    move-result v5

    move/from16 v6, p1

    if-ne v5, v6, :cond_2

    const/16 v5, 0x3023

    invoke-direct {v4, v3, v5}, Lcom/gameloft/glf/GL2JNIView;->attr(Landroid/opengl/EGLConfig;I)I

    move-result v5

    move/from16 v7, p2

    if-ne v5, v7, :cond_3

    const/16 v5, 0x3022

    invoke-direct {v4, v3, v5}, Lcom/gameloft/glf/GL2JNIView;->attr(Landroid/opengl/EGLConfig;I)I

    move-result v5

    move/from16 v8, p3

    if-ne v5, v8, :cond_4

    .line 388
    const/16 v5, 0x3021

    invoke-direct {v4, v3, v5}, Lcom/gameloft/glf/GL2JNIView;->attr(Landroid/opengl/EGLConfig;I)I

    move-result v5

    move/from16 v9, p4

    if-ne v5, v9, :cond_5

    const/16 v5, 0x3031

    invoke-direct {v4, v3, v5}, Lcom/gameloft/glf/GL2JNIView;->attr(Landroid/opengl/EGLConfig;I)I

    move-result v5

    if-ne v5, v1, :cond_5

    .line 389
    return-object v3

    .line 387
    :cond_2
    move/from16 v7, p2

    :cond_3
    move/from16 v8, p3

    :cond_4
    move/from16 v9, p4

    .line 385
    :cond_5
    add-int/lit8 v0, v0, 0x1

    goto :goto_1

    .line 392
    :cond_6
    return-object v2
.end method

.method private pace()V
    .locals 8

    .line 283
    iget-wide v0, p0, Lcom/gameloft/glf/GL2JNIView;->mFramePeriod:J

    const-wide/16 v2, 0x0

    cmp-long v0, v0, v2

    if-nez v0, :cond_0

    return-void

    .line 284
    :cond_0
    invoke-static {}, Ljava/lang/System;->nanoTime()J

    move-result-wide v0

    .line 285
    iget-wide v4, p0, Lcom/gameloft/glf/GL2JNIView;->mNextFrame:J

    sub-long v4, v0, v4

    iget-wide v6, p0, Lcom/gameloft/glf/GL2JNIView;->mFramePeriod:J

    cmp-long v4, v4, v6

    if-lez v4, :cond_1

    .line 286
    iput-wide v0, p0, Lcom/gameloft/glf/GL2JNIView;->mNextFrame:J

    goto :goto_1

    .line 288
    :cond_1
    :goto_0
    iget-wide v4, p0, Lcom/gameloft/glf/GL2JNIView;->mNextFrame:J

    sub-long/2addr v4, v0

    cmp-long v0, v4, v2

    if-lez v0, :cond_2

    invoke-static {v4, v5}, Ljava/util/concurrent/locks/LockSupport;->parkNanos(J)V

    invoke-static {}, Ljava/lang/System;->nanoTime()J

    move-result-wide v0

    goto :goto_0

    .line 290
    :cond_2
    :goto_1
    iget-wide v0, p0, Lcom/gameloft/glf/GL2JNIView;->mNextFrame:J

    iget-wide v2, p0, Lcom/gameloft/glf/GL2JNIView;->mFramePeriod:J

    add-long/2addr v0, v2

    iput-wide v0, p0, Lcom/gameloft/glf/GL2JNIView;->mNextFrame:J

    .line 291
    return-void
.end method

.method private static prop(Ljava/lang/String;)Ljava/lang/String;
    .locals 5

    .line 402
    :try_start_0
    const-string v0, "android.os.SystemProperties"

    invoke-static {v0}, Ljava/lang/Class;->forName(Ljava/lang/String;)Ljava/lang/Class;

    move-result-object v0

    .line 403
    const-string v1, "get"

    const/4 v2, 0x1

    new-array v2, v2, [Ljava/lang/Class;

    const-class v3, Ljava/lang/String;

    const/4 v4, 0x0

    aput-object v3, v2, v4

    invoke-virtual {v0, v1, v2}, Ljava/lang/Class;->getMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;

    move-result-object v0

    filled-new-array {p0}, [Ljava/lang/Object;

    move-result-object p0

    const/4 v1, 0x0

    invoke-virtual {v0, v1, p0}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object p0

    check-cast p0, Ljava/lang/String;
    :try_end_0
    .catch Ljava/lang/ReflectiveOperationException; {:try_start_0 .. :try_end_0} :catch_0

    return-object p0

    .line 404
    :catch_0
    move-exception p0

    .line 405
    const-string p0, ""

    return-object p0
.end method

.method private releaseWindow()V
    .locals 4

    .line 431
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    sget-object v1, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    sget-object v2, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    sget-object v3, Landroid/opengl/EGL14;->EGL_NO_CONTEXT:Landroid/opengl/EGLContext;

    invoke-static {v0, v1, v2, v3}, Landroid/opengl/EGL14;->eglMakeCurrent(Landroid/opengl/EGLDisplay;Landroid/opengl/EGLSurface;Landroid/opengl/EGLSurface;Landroid/opengl/EGLContext;)Z

    .line 432
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    iget-object v1, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    invoke-static {v0, v1}, Landroid/opengl/EGL14;->eglDestroySurface(Landroid/opengl/EGLDisplay;Landroid/opengl/EGLSurface;)Z

    .line 433
    sget-object v0, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    iput-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    .line 434
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mSurfaces:[Landroid/opengl/EGLSurface;

    const/4 v1, 0x0

    sget-object v2, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    aput-object v2, v0, v1

    .line 435
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    monitor-enter v0

    .line 436
    :try_start_0
    iget-object v1, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    invoke-virtual {v1}, Ljava/lang/Object;->notifyAll()V

    .line 437
    monitor-exit v0

    .line 438
    return-void

    .line 437
    :catchall_0
    move-exception v1

    monitor-exit v0
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    throw v1
.end method

.method private renderLoop()V
    .locals 9

    .line 212
    const/4 v0, 0x0

    move v1, v0

    .line 217
    :goto_0
    iget-object v2, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    monitor-enter v2

    .line 218
    :goto_1
    :try_start_0
    iget-boolean v3, p0, Lcom/gameloft/glf/GL2JNIView;->mQuit:Z

    const/4 v4, 0x1

    if-nez v3, :cond_2

    iget-boolean v3, p0, Lcom/gameloft/glf/GL2JNIView;->mPaused:Z

    if-nez v3, :cond_0

    iget-object v3, p0, Lcom/gameloft/glf/GL2JNIView;->mHolder:Landroid/view/SurfaceHolder;

    if-nez v3, :cond_2

    .line 219
    :cond_0
    iget-object v3, p0, Lcom/gameloft/glf/GL2JNIView;->mHolder:Landroid/view/SurfaceHolder;

    if-nez v3, :cond_1

    iget-object v3, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    sget-object v5, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    if-eq v3, v5, :cond_1

    invoke-direct {p0}, Lcom/gameloft/glf/GL2JNIView;->releaseWindow()V

    .line 220
    :cond_1
    iget-object v3, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    invoke-virtual {v3}, Ljava/lang/Object;->notifyAll()V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_2

    .line 222
    :try_start_1
    iget-object v3, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    invoke-virtual {v3}, Ljava/lang/Object;->wait()V
    :try_end_1
    .catch Ljava/lang/InterruptedException; {:try_start_1 .. :try_end_1} :catch_0
    .catchall {:try_start_1 .. :try_end_1} :catchall_2

    .line 225
    :goto_2
    goto :goto_1

    .line 223
    :catch_0
    move-exception v3

    .line 224
    :try_start_2
    iput-boolean v4, p0, Lcom/gameloft/glf/GL2JNIView;->mQuit:Z

    goto :goto_2

    .line 227
    :cond_2
    iget-boolean v3, p0, Lcom/gameloft/glf/GL2JNIView;->mQuit:Z

    if-eqz v3, :cond_3

    monitor-exit v2

    goto :goto_3

    .line 228
    :cond_3
    iget-object v3, p0, Lcom/gameloft/glf/GL2JNIView;->mHolder:Landroid/view/SurfaceHolder;

    .line 229
    iget-boolean v5, p0, Lcom/gameloft/glf/GL2JNIView;->mSizeChanged:Z

    .line 230
    iput-boolean v0, p0, Lcom/gameloft/glf/GL2JNIView;->mSizeChanged:Z

    .line 231
    iget v6, p0, Lcom/gameloft/glf/GL2JNIView;->mWidth:I

    .line 232
    iget v7, p0, Lcom/gameloft/glf/GL2JNIView;->mHeight:I

    .line 233
    monitor-exit v2
    :try_end_2
    .catchall {:try_start_2 .. :try_end_2} :catchall_2

    .line 234
    iget-object v2, p0, Lcom/gameloft/glf/GL2JNIView;->mContexts:[Landroid/opengl/EGLContext;

    if-nez v2, :cond_4

    invoke-direct {p0}, Lcom/gameloft/glf/GL2JNIView;->createContexts()Z

    move-result v2

    if-nez v2, :cond_4

    .line 235
    const-string v0, "GLF"

    const-string v1, "impossibile creare il contesto GL"

    invoke-static {v0, v1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    .line 236
    goto :goto_3

    .line 238
    :cond_4
    iget-object v2, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    sget-object v8, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    if-ne v2, v8, :cond_5

    invoke-direct {p0, v3}, Lcom/gameloft/glf/GL2JNIView;->createWindow(Landroid/view/SurfaceHolder;)Z

    move-result v2

    if-nez v2, :cond_5

    .line 239
    iget-object v2, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    monitor-enter v2

    .line 241
    :try_start_3
    iget-object v3, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    const-wide/16 v5, 0x64

    invoke-virtual {v3, v5, v6}, Ljava/lang/Object;->wait(J)V
    :try_end_3
    .catch Ljava/lang/InterruptedException; {:try_start_3 .. :try_end_3} :catch_1
    .catchall {:try_start_3 .. :try_end_3} :catchall_0

    .line 244
    nop

    .line 245
    :try_start_4
    monitor-exit v2

    .line 246
    goto :goto_0

    .line 245
    :catchall_0
    move-exception v0

    goto :goto_4

    .line 242
    :catch_1
    move-exception v0

    .line 243
    monitor-exit v2
    :try_end_4
    .catchall {:try_start_4 .. :try_end_4} :catchall_0

    .line 269
    :goto_3
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    monitor-enter v0

    .line 270
    :try_start_5
    iput-boolean v4, p0, Lcom/gameloft/glf/GL2JNIView;->mQuit:Z

    .line 271
    iget-object v1, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    invoke-virtual {v1}, Ljava/lang/Object;->notifyAll()V

    .line 272
    monitor-exit v0

    .line 273
    return-void

    .line 272
    :catchall_1
    move-exception v1

    monitor-exit v0
    :try_end_5
    .catchall {:try_start_5 .. :try_end_5} :catchall_1

    throw v1

    .line 245
    :goto_4
    :try_start_6
    monitor-exit v2
    :try_end_6
    .catchall {:try_start_6 .. :try_end_6} :catchall_0

    throw v0

    .line 248
    :cond_5
    if-nez v1, :cond_6

    .line 249
    const-string v1, "GLF"

    const-string v2, "onSurfaceCreated"

    invoke-static {v1, v2}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 250
    invoke-static {v4}, Lcom/gameloft/glf/GL2JNILib;->stateChanged(Z)V

    .line 251
    move v1, v4

    .line 253
    :cond_6
    if-eqz v5, :cond_8

    .line 254
    new-instance v2, Landroid/graphics/Point;

    invoke-direct {v2}, Landroid/graphics/Point;-><init>()V

    .line 255
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIView;->getDisplay()Landroid/view/Display;

    move-result-object v3

    if-eqz v3, :cond_7

    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIView;->getDisplay()Landroid/view/Display;

    move-result-object v3

    invoke-virtual {v3, v2}, Landroid/view/Display;->getRealSize(Landroid/graphics/Point;)V

    .line 256
    :cond_7
    const-string v3, "GLF"

    new-instance v5, Ljava/lang/StringBuilder;

    invoke-direct {v5}, Ljava/lang/StringBuilder;-><init>()V

    const-string v8, "onSurfaceChanged "

    invoke-virtual {v5, v8}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v5

    const-string v8, "x"

    invoke-virtual {v5, v8}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    invoke-virtual {v5, v7}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v5

    const-string v8, " (display "

    invoke-virtual {v5, v8}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    iget v8, v2, Landroid/graphics/Point;->x:I

    invoke-virtual {v5, v8}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v5

    const-string v8, "x"

    invoke-virtual {v5, v8}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    iget v2, v2, Landroid/graphics/Point;->y:I

    invoke-virtual {v5, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v2

    const-string v5, ")"

    invoke-virtual {v2, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v2

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v2

    invoke-static {v3, v2}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 257
    if-le v6, v7, :cond_8

    invoke-static {v6, v7}, Lcom/gameloft/glf/GL2JNILib;->resize(II)V

    .line 259
    :cond_8
    :goto_5
    iget-object v2, p0, Lcom/gameloft/glf/GL2JNIView;->mTouches:Ljava/util/concurrent/ConcurrentLinkedQueue;

    invoke-virtual {v2}, Ljava/util/concurrent/ConcurrentLinkedQueue;->poll()Ljava/lang/Object;

    move-result-object v2

    check-cast v2, [I

    if-eqz v2, :cond_9

    aget v3, v2, v0

    aget v5, v2, v4

    const/4 v6, 0x2

    aget v6, v2, v6

    const/4 v7, 0x3

    aget v2, v2, v7

    invoke-static {v3, v5, v6, v2}, Lcom/gameloft/glf/GL2JNILib;->touchEvent(IIII)V

    goto :goto_5

    .line 260
    :cond_9
    :goto_6
    iget-object v2, p0, Lcom/gameloft/glf/GL2JNIView;->mEvents:Ljava/util/concurrent/ConcurrentLinkedQueue;

    invoke-virtual {v2}, Ljava/util/concurrent/ConcurrentLinkedQueue;->poll()Ljava/lang/Object;

    move-result-object v2

    check-cast v2, Ljava/lang/Runnable;

    if-eqz v2, :cond_a

    invoke-interface {v2}, Ljava/lang/Runnable;->run()V

    goto :goto_6

    .line 261
    :cond_a
    invoke-static {}, Lcom/apkvision/mc4av/Gamepad;->onFrame()V

    .line 262
    invoke-direct {p0}, Lcom/gameloft/glf/GL2JNIView;->pace()V

    .line 263
    invoke-static {}, Lcom/gameloft/glf/GL2JNILib;->step()V

    .line 264
    iget-boolean v2, p0, Lcom/gameloft/glf/GL2JNIView;->mSwapFailed:Z

    if-eqz v2, :cond_b

    .line 265
    iput-boolean v0, p0, Lcom/gameloft/glf/GL2JNIView;->mSwapFailed:Z

    .line 266
    invoke-direct {p0}, Lcom/gameloft/glf/GL2JNIView;->releaseWindow()V

    .line 268
    :cond_b
    goto/16 :goto_0

    .line 233
    :catchall_2
    move-exception v0

    :try_start_7
    monitor-exit v2
    :try_end_7
    .catchall {:try_start_7 .. :try_end_7} :catchall_2

    throw v0
.end method


# virtual methods
.method protected onLayout(ZIIII)V
    .locals 1

    .line 149
    invoke-super/range {p0 .. p5}, Landroid/view/SurfaceView;->onLayout(ZIIII)V

    .line 150
    move v0, p5

    move p5, p4

    move p4, p3

    move p3, p2

    move p2, p1

    move-object p1, p0

    if-eqz p2, :cond_0

    new-instance p2, Landroid/graphics/Rect;

    sub-int p3, p5, p3

    sub-int p5, v0, p4

    const/4 p4, 0x0

    invoke-direct {p2, p4, p4, p3, p5}, Landroid/graphics/Rect;-><init>(IIII)V

    invoke-static {p2}, Ljava/util/Collections;->singletonList(Ljava/lang/Object;)Ljava/util/List;

    move-result-object p2

    invoke-virtual {p0, p2}, Lcom/gameloft/glf/GL2JNIView;->setSystemGestureExclusionRects(Ljava/util/List;)V

    .line 151
    :cond_0
    return-void
.end method

.method onPause()V
    .locals 2

    .line 126
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    monitor-enter v0

    .line 127
    const/4 v1, 0x1

    :try_start_0
    iput-boolean v1, p0, Lcom/gameloft/glf/GL2JNIView;->mPaused:Z

    .line 128
    monitor-exit v0

    .line 129
    return-void

    .line 128
    :catchall_0
    move-exception v1

    monitor-exit v0
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    throw v1
.end method

.method onResume()V
    .locals 2

    .line 132
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    monitor-enter v0

    .line 133
    const/4 v1, 0x0

    :try_start_0
    iput-boolean v1, p0, Lcom/gameloft/glf/GL2JNIView;->mPaused:Z

    .line 134
    iget-object v1, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    invoke-virtual {v1}, Ljava/lang/Object;->notifyAll()V

    .line 135
    monitor-exit v0

    .line 136
    return-void

    .line 135
    :catchall_0
    move-exception v1

    monitor-exit v0
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    throw v1
.end method

.method public onTouchEvent(Landroid/view/MotionEvent;)Z
    .locals 7

    .line 160
    invoke-static {p1}, Lcom/apkvision/mc4av/Gamepad;->onTouch(Landroid/view/MotionEvent;)V

    .line 161
    invoke-virtual {p1}, Landroid/view/MotionEvent;->getActionMasked()I

    move-result v0

    .line 162
    const/4 v1, 0x0

    const/4 v2, 0x1

    packed-switch v0, :pswitch_data_0

    :pswitch_0
    goto :goto_1

    .line 174
    :pswitch_1
    nop

    :goto_0
    invoke-virtual {p1}, Landroid/view/MotionEvent;->getPointerCount()I

    move-result v0

    if-ge v1, v0, :cond_0

    .line 175
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mTouches:Ljava/util/concurrent/ConcurrentLinkedQueue;

    invoke-virtual {p1, v1}, Landroid/view/MotionEvent;->getX(I)F

    move-result v3

    float-to-int v3, v3

    invoke-virtual {p1, v1}, Landroid/view/MotionEvent;->getY(I)F

    move-result v4

    float-to-int v4, v4

    invoke-virtual {p1, v1}, Landroid/view/MotionEvent;->getPointerId(I)I

    move-result v5

    const/4 v6, 0x2

    filled-new-array {v6, v3, v4, v5}, [I

    move-result-object v3

    invoke-virtual {v0, v3}, Ljava/util/concurrent/ConcurrentLinkedQueue;->add(Ljava/lang/Object;)Z

    .line 174
    add-int/lit8 v1, v1, 0x1

    goto :goto_0

    .line 176
    :cond_0
    goto :goto_1

    .line 168
    :pswitch_2
    invoke-virtual {p1}, Landroid/view/MotionEvent;->getActionIndex()I

    move-result v3

    .line 169
    if-eqz v0, :cond_1

    const/4 v4, 0x5

    if-ne v0, v4, :cond_2

    :cond_1
    move v1, v2

    .line 170
    :cond_2
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mTouches:Ljava/util/concurrent/ConcurrentLinkedQueue;

    invoke-virtual {p1, v3}, Landroid/view/MotionEvent;->getX(I)F

    move-result v4

    float-to-int v4, v4

    invoke-virtual {p1, v3}, Landroid/view/MotionEvent;->getY(I)F

    move-result v5

    float-to-int v5, v5

    invoke-virtual {p1, v3}, Landroid/view/MotionEvent;->getPointerId(I)I

    move-result p1

    filled-new-array {v1, v4, v5, p1}, [I

    move-result-object p1

    invoke-virtual {v0, p1}, Ljava/util/concurrent/ConcurrentLinkedQueue;->add(Ljava/lang/Object;)Z

    .line 171
    nop

    .line 180
    :goto_1
    return v2

    nop

    :pswitch_data_0
    .packed-switch 0x0
        :pswitch_2
        :pswitch_2
        :pswitch_1
        :pswitch_2
        :pswitch_0
        :pswitch_2
        :pswitch_2
    .end packed-switch
.end method

.method queue(Ljava/lang/Runnable;)V
    .locals 1

    .line 155
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mEvents:Ljava/util/concurrent/ConcurrentLinkedQueue;

    invoke-virtual {v0, p1}, Ljava/util/concurrent/ConcurrentLinkedQueue;->add(Ljava/lang/Object;)Z

    .line 156
    return-void
.end method

.method setCurrentContext(I)Z
    .locals 5

    .line 198
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    .line 199
    iget-object v1, p0, Lcom/gameloft/glf/GL2JNIView;->mContexts:[Landroid/opengl/EGLContext;

    .line 200
    iget-object v2, p0, Lcom/gameloft/glf/GL2JNIView;->mSurfaces:[Landroid/opengl/EGLSurface;

    .line 201
    sget-object v3, Landroid/opengl/EGL14;->EGL_NO_DISPLAY:Landroid/opengl/EGLDisplay;

    const/4 v4, 0x0

    if-eq v0, v3, :cond_4

    if-nez v1, :cond_0

    goto :goto_0

    .line 202
    :cond_0
    if-gez p1, :cond_1

    sget-object p1, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    sget-object v1, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    sget-object v2, Landroid/opengl/EGL14;->EGL_NO_CONTEXT:Landroid/opengl/EGLContext;

    invoke-static {v0, p1, v1, v2}, Landroid/opengl/EGL14;->eglMakeCurrent(Landroid/opengl/EGLDisplay;Landroid/opengl/EGLSurface;Landroid/opengl/EGLSurface;Landroid/opengl/EGLContext;)Z

    move-result p1

    return p1

    .line 203
    :cond_1
    array-length v3, v1

    if-lt p1, v3, :cond_2

    return v4

    .line 204
    :cond_2
    aget-object v3, v2, p1

    aget-object v2, v2, p1

    aget-object v1, v1, p1

    invoke-static {v0, v3, v2, v1}, Landroid/opengl/EGL14;->eglMakeCurrent(Landroid/opengl/EGLDisplay;Landroid/opengl/EGLSurface;Landroid/opengl/EGLSurface;Landroid/opengl/EGLContext;)Z

    move-result v0

    .line 205
    if-nez v0, :cond_3

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "setCurrentContext("

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1, p1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object p1

    const-string v1, ") fallita: 0x"

    invoke-virtual {p1, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-static {}, Landroid/opengl/EGL14;->eglGetError()I

    move-result v1

    invoke-static {v1}, Ljava/lang/Integer;->toHexString(I)Ljava/lang/String;

    move-result-object v1

    invoke-virtual {p1, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p1

    const-string v1, "GLF"

    invoke-static {v1, p1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I

    .line 206
    :cond_3
    return v0

    .line 201
    :cond_4
    :goto_0
    return v4
.end method

.method public surfaceChanged(Landroid/view/SurfaceHolder;III)V
    .locals 0

    .line 100
    iget-object p2, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    monitor-enter p2

    .line 101
    :try_start_0
    iput-object p1, p0, Lcom/gameloft/glf/GL2JNIView;->mHolder:Landroid/view/SurfaceHolder;

    .line 102
    iput p3, p0, Lcom/gameloft/glf/GL2JNIView;->mWidth:I

    .line 103
    iput p4, p0, Lcom/gameloft/glf/GL2JNIView;->mHeight:I

    .line 104
    const/4 p1, 0x1

    iput-boolean p1, p0, Lcom/gameloft/glf/GL2JNIView;->mSizeChanged:Z

    .line 105
    iget-object p1, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    invoke-virtual {p1}, Ljava/lang/Object;->notifyAll()V

    .line 106
    monitor-exit p2

    .line 107
    return-void

    .line 106
    :catchall_0
    move-exception p1

    monitor-exit p2
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    throw p1
.end method

.method public surfaceCreated(Landroid/view/SurfaceHolder;)V
    .locals 0

    .line 96
    return-void
.end method

.method public surfaceDestroyed(Landroid/view/SurfaceHolder;)V
    .locals 2

    .line 111
    iget-object p1, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    monitor-enter p1

    .line 112
    const/4 v0, 0x0

    :try_start_0
    iput-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mHolder:Landroid/view/SurfaceHolder;

    .line 113
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    invoke-virtual {v0}, Ljava/lang/Object;->notifyAll()V

    .line 115
    :goto_0
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    sget-object v1, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    if-eq v0, v1, :cond_0

    iget-boolean v0, p0, Lcom/gameloft/glf/GL2JNIView;->mQuit:Z
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    if-nez v0, :cond_0

    .line 117
    :try_start_1
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mLock:Ljava/lang/Object;

    invoke-virtual {v0}, Ljava/lang/Object;->wait()V
    :try_end_1
    .catch Ljava/lang/InterruptedException; {:try_start_1 .. :try_end_1} :catch_0
    .catchall {:try_start_1 .. :try_end_1} :catchall_0

    .line 120
    goto :goto_0

    .line 118
    :catch_0
    move-exception v0

    .line 119
    :try_start_2
    monitor-exit p1

    return-void

    .line 122
    :cond_0
    monitor-exit p1

    .line 123
    return-void

    .line 122
    :catchall_0
    move-exception v0

    monitor-exit p1
    :try_end_2
    .catchall {:try_start_2 .. :try_end_2} :catchall_0

    throw v0
.end method

.method swapBuffers()V
    .locals 3

    .line 189
    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    sget-object v1, Landroid/opengl/EGL14;->EGL_NO_SURFACE:Landroid/opengl/EGLSurface;

    if-eq v0, v1, :cond_3

    iget-object v0, p0, Lcom/gameloft/glf/GL2JNIView;->mDisplay:Landroid/opengl/EGLDisplay;

    iget-object v1, p0, Lcom/gameloft/glf/GL2JNIView;->mWindow:Landroid/opengl/EGLSurface;

    invoke-static {v0, v1}, Landroid/opengl/EGL14;->eglSwapBuffers(Landroid/opengl/EGLDisplay;Landroid/opengl/EGLSurface;)Z

    move-result v0

    if-eqz v0, :cond_0

    goto :goto_0

    .line 190
    :cond_0
    invoke-static {}, Landroid/opengl/EGL14;->eglGetError()I

    move-result v0

    .line 191
    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "eglSwapBuffers: 0x"

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-static {v0}, Ljava/lang/Integer;->toHexString(I)Ljava/lang/String;

    move-result-object v2

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    const-string v2, "GLF"

    invoke-static {v2, v1}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    .line 192
    const/16 v1, 0x300d

    if-eq v0, v1, :cond_1

    const/16 v1, 0x300b

    if-ne v0, v1, :cond_2

    :cond_1
    const/4 v0, 0x1

    iput-boolean v0, p0, Lcom/gameloft/glf/GL2JNIView;->mSwapFailed:Z

    .line 193
    :cond_2
    return-void

    .line 189
    :cond_3
    :goto_0
    return-void
.end method
