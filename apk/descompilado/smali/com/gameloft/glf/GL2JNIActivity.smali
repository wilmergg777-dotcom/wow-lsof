.class public abstract Lcom/gameloft/glf/GL2JNIActivity;
.super Landroid/app/Activity;
.source "GL2JNIActivity.java"


# static fields
.field private static final TAG:Ljava/lang/String; = "GLF"

.field public static d:Lcom/gameloft/glf/GL2JNIActivity;

.field public static e:Lcom/gameloft/glf/GL2JNIView;

.field static sRoot:Landroid/widget/FrameLayout;


# instance fields
.field private mEngineStarted:Z

.field private mPaused:Z


# direct methods
.method public constructor <init>()V
    .locals 0

    .line 21
    invoke-direct {p0}, Landroid/app/Activity;-><init>()V

    return-void
.end method

.method public static SetOrientation(I)V
    .locals 2

    .line 183
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "SetOrientation "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p0}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object p0

    invoke-virtual {p0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p0

    const-string v0, "GLF"

    invoke-static {v0, p0}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    .line 184
    return-void
.end method

.method public static exitGame()V
    .locals 2

    .line 187
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    new-instance v1, Lcom/gameloft/glf/GL2JNIActivity$3;

    invoke-direct {v1}, Lcom/gameloft/glf/GL2JNIActivity$3;-><init>()V

    invoke-virtual {v0, v1}, Lcom/gameloft/glf/GL2JNIActivity;->runOnUiThread(Ljava/lang/Runnable;)V

    .line 194
    return-void
.end method

.method public static getSDFolder()Ljava/lang/String;
    .locals 1

    .line 197
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    invoke-virtual {v0}, Lcom/gameloft/glf/GL2JNIActivity;->gameDataDir()Ljava/lang/String;

    move-result-object v0

    return-object v0
.end method

.method private hideSystemBars()V
    .locals 2

    .line 173
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIActivity;->getWindow()Landroid/view/Window;

    move-result-object v0

    invoke-virtual {v0}, Landroid/view/Window;->getDecorView()Landroid/view/View;

    move-result-object v0

    const/16 v1, 0x1706

    invoke-virtual {v0, v1}, Landroid/view/View;->setSystemUiVisibility(I)V

    .line 177
    return-void
.end method

.method private sendKey(IZ)Z
    .locals 2

    .line 126
    const/16 v0, 0x18

    if-eq p1, v0, :cond_2

    const/16 v0, 0x19

    if-ne p1, v0, :cond_0

    goto :goto_0

    .line 127
    :cond_0
    iget-boolean v0, p0, Lcom/gameloft/glf/GL2JNIActivity;->mEngineStarted:Z

    if-eqz v0, :cond_1

    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    if-eqz v0, :cond_1

    .line 128
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    new-instance v1, Lcom/gameloft/glf/GL2JNIActivity$1;

    invoke-direct {v1, p0, p1, p2}, Lcom/gameloft/glf/GL2JNIActivity$1;-><init>(Lcom/gameloft/glf/GL2JNIActivity;IZ)V

    invoke-virtual {v0, v1}, Lcom/gameloft/glf/GL2JNIView;->queue(Ljava/lang/Runnable;)V

    .line 135
    :cond_1
    const/4 p1, 0x1

    return p1

    .line 126
    :cond_2
    :goto_0
    const/4 p1, 0x0

    return p1
.end method

.method private startEngine()V
    .locals 1

    .line 72
    iget-boolean v0, p0, Lcom/gameloft/glf/GL2JNIActivity;->mEngineStarted:Z

    if-eqz v0, :cond_0

    return-void

    .line 73
    :cond_0
    invoke-static {}, Lcom/gameloft/glf/GL2JNILib;->init()V

    .line 74
    const/4 v0, 0x1

    iput-boolean v0, p0, Lcom/gameloft/glf/GL2JNIActivity;->mEngineStarted:Z

    .line 75
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIActivity;->onEngineStarted()V

    .line 76
    return-void
.end method


# virtual methods
.method createView()V
    .locals 3

    .line 141
    new-instance v0, Lcom/gameloft/glf/GL2JNIActivity$2;

    invoke-direct {v0, p0}, Lcom/gameloft/glf/GL2JNIActivity$2;-><init>(Lcom/gameloft/glf/GL2JNIActivity;)V

    .line 151
    invoke-static {}, Landroid/os/Looper;->myLooper()Landroid/os/Looper;

    move-result-object v1

    invoke-static {}, Landroid/os/Looper;->getMainLooper()Landroid/os/Looper;

    move-result-object v2

    if-ne v1, v2, :cond_0

    invoke-interface {v0}, Ljava/lang/Runnable;->run()V

    goto :goto_0

    .line 152
    :cond_0
    invoke-virtual {p0, v0}, Lcom/gameloft/glf/GL2JNIActivity;->runOnUiThread(Ljava/lang/Runnable;)V

    .line 153
    :goto_0
    return-void
.end method

.method public dispatchGenericMotionEvent(Landroid/view/MotionEvent;)Z
    .locals 1

    .line 121
    iget-boolean v0, p0, Lcom/gameloft/glf/GL2JNIActivity;->mEngineStarted:Z

    if-eqz v0, :cond_0

    invoke-static {p1}, Lcom/apkvision/mc4av/Gamepad;->onMotion(Landroid/view/MotionEvent;)Z

    move-result v0

    if-eqz v0, :cond_0

    const/4 p1, 0x1

    return p1

    .line 122
    :cond_0
    invoke-super {p0, p1}, Landroid/app/Activity;->dispatchGenericMotionEvent(Landroid/view/MotionEvent;)Z

    move-result p1

    return p1
.end method

.method enableAccelerometer(ZF)V
    .locals 0

    .line 156
    return-void
.end method

.method enableGyroscope(ZF)V
    .locals 0

    .line 158
    return-void
.end method

.method public abstract gameDataDir()Ljava/lang/String;
.end method

.method getWindowHeight()I
    .locals 2

    .line 167
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIActivity;->getWindow()Landroid/view/Window;

    move-result-object v0

    invoke-virtual {v0}, Landroid/view/Window;->getDecorView()Landroid/view/View;

    move-result-object v0

    .line 168
    sget-object v1, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    if-eqz v1, :cond_0

    sget-object v1, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    invoke-virtual {v1}, Lcom/gameloft/glf/GL2JNIView;->getHeight()I

    move-result v1

    if-lez v1, :cond_0

    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    invoke-virtual {v0}, Lcom/gameloft/glf/GL2JNIView;->getHeight()I

    move-result v0

    goto :goto_0

    :cond_0
    invoke-virtual {v0}, Landroid/view/View;->getHeight()I

    move-result v1

    if-lez v1, :cond_1

    invoke-virtual {v0}, Landroid/view/View;->getHeight()I

    move-result v0

    goto :goto_0

    .line 169
    :cond_1
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIActivity;->getResources()Landroid/content/res/Resources;

    move-result-object v0

    invoke-virtual {v0}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;

    move-result-object v0

    iget v0, v0, Landroid/util/DisplayMetrics;->heightPixels:I

    .line 168
    :goto_0
    return v0
.end method

.method getWindowWidth()I
    .locals 2

    .line 161
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIActivity;->getWindow()Landroid/view/Window;

    move-result-object v0

    invoke-virtual {v0}, Landroid/view/Window;->getDecorView()Landroid/view/View;

    move-result-object v0

    .line 162
    sget-object v1, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    if-eqz v1, :cond_0

    sget-object v1, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    invoke-virtual {v1}, Lcom/gameloft/glf/GL2JNIView;->getWidth()I

    move-result v1

    if-lez v1, :cond_0

    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    invoke-virtual {v0}, Lcom/gameloft/glf/GL2JNIView;->getWidth()I

    move-result v0

    goto :goto_0

    :cond_0
    invoke-virtual {v0}, Landroid/view/View;->getWidth()I

    move-result v1

    if-lez v1, :cond_1

    invoke-virtual {v0}, Landroid/view/View;->getWidth()I

    move-result v0

    goto :goto_0

    .line 163
    :cond_1
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIActivity;->getResources()Landroid/content/res/Resources;

    move-result-object v0

    invoke-virtual {v0}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;

    move-result-object v0

    iget v0, v0, Landroid/util/DisplayMetrics;->widthPixels:I

    .line 162
    :goto_0
    return v0
.end method

.method protected onCreate(Landroid/os/Bundle;)V
    .locals 1

    .line 47
    invoke-super {p0, p1}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V

    .line 48
    sput-object p0, Lcom/gameloft/glf/GL2JNIActivity;->d:Lcom/gameloft/glf/GL2JNIActivity;

    .line 49
    invoke-static {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->setContext(Landroid/content/Context;)V

    .line 51
    const-string p1, "ModernCombat4"

    invoke-static {p1}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V

    .line 52
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIActivity;->onLibraryLoaded()V

    .line 53
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIActivity;->getWindow()Landroid/view/Window;

    move-result-object p1

    const/16 v0, 0x480

    invoke-virtual {p1, v0}, Landroid/view/Window;->addFlags(I)V

    .line 55
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIActivity;->getWindow()Landroid/view/Window;

    move-result-object p1

    invoke-virtual {p1}, Landroid/view/Window;->getAttributes()Landroid/view/WindowManager$LayoutParams;

    move-result-object p1

    .line 56
    const/4 v0, 0x1

    iput v0, p1, Landroid/view/WindowManager$LayoutParams;->layoutInDisplayCutoutMode:I

    .line 57
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIActivity;->getWindow()Landroid/view/Window;

    move-result-object v0

    invoke-virtual {v0, p1}, Landroid/view/Window;->setAttributes(Landroid/view/WindowManager$LayoutParams;)V

    .line 58
    invoke-direct {p0}, Lcom/gameloft/glf/GL2JNIActivity;->hideSystemBars()V

    .line 59
    new-instance p1, Landroid/widget/FrameLayout;

    invoke-direct {p1, p0}, Landroid/widget/FrameLayout;-><init>(Landroid/content/Context;)V

    sput-object p1, Lcom/gameloft/glf/GL2JNIActivity;->sRoot:Landroid/widget/FrameLayout;

    .line 60
    sget-object p1, Lcom/gameloft/glf/GL2JNIActivity;->sRoot:Landroid/widget/FrameLayout;

    invoke-virtual {p0, p1}, Lcom/gameloft/glf/GL2JNIActivity;->setContentView(Landroid/view/View;)V

    .line 61
    invoke-static {p0}, Lcom/apkvision/mc4av/Gamepad;->attach(Landroid/app/Activity;)V

    .line 62
    return-void
.end method

.method protected onEngineStarted()V
    .locals 0

    .line 38
    return-void
.end method

.method protected onGamePause()V
    .locals 0

    .line 41
    return-void
.end method

.method protected onGameResume()V
    .locals 0

    .line 43
    return-void
.end method

.method public onKeyDown(ILandroid/view/KeyEvent;)Z
    .locals 2

    .line 109
    iget-boolean v0, p0, Lcom/gameloft/glf/GL2JNIActivity;->mEngineStarted:Z

    const/4 v1, 0x1

    if-eqz v0, :cond_0

    invoke-static {p1, p2, v1}, Lcom/apkvision/mc4av/Gamepad;->onKey(ILandroid/view/KeyEvent;Z)Z

    move-result p2

    if-eqz p2, :cond_0

    return v1

    .line 110
    :cond_0
    invoke-direct {p0, p1, v1}, Lcom/gameloft/glf/GL2JNIActivity;->sendKey(IZ)Z

    move-result p1

    return p1
.end method

.method public onKeyUp(ILandroid/view/KeyEvent;)Z
    .locals 2

    .line 115
    iget-boolean v0, p0, Lcom/gameloft/glf/GL2JNIActivity;->mEngineStarted:Z

    const/4 v1, 0x0

    if-eqz v0, :cond_0

    invoke-static {p1, p2, v1}, Lcom/apkvision/mc4av/Gamepad;->onKey(ILandroid/view/KeyEvent;Z)Z

    move-result p2

    if-eqz p2, :cond_0

    const/4 p1, 0x1

    return p1

    .line 116
    :cond_0
    invoke-direct {p0, p1, v1}, Lcom/gameloft/glf/GL2JNIActivity;->sendKey(IZ)Z

    move-result p1

    return p1
.end method

.method protected onLibraryLoaded()V
    .locals 0

    .line 35
    return-void
.end method

.method protected onPause()V
    .locals 1

    .line 91
    invoke-super {p0}, Landroid/app/Activity;->onPause()V

    .line 92
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    if-eqz v0, :cond_0

    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    invoke-virtual {v0}, Lcom/gameloft/glf/GL2JNIView;->onPause()V

    .line 93
    :cond_0
    iget-boolean v0, p0, Lcom/gameloft/glf/GL2JNIActivity;->mEngineStarted:Z

    if-eqz v0, :cond_1

    iget-boolean v0, p0, Lcom/gameloft/glf/GL2JNIActivity;->mPaused:Z

    if-nez v0, :cond_1

    .line 94
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIActivity;->onGamePause()V

    .line 95
    const/4 v0, 0x1

    iput-boolean v0, p0, Lcom/gameloft/glf/GL2JNIActivity;->mPaused:Z

    .line 97
    :cond_1
    return-void
.end method

.method protected onResume()V
    .locals 1

    .line 80
    invoke-super {p0}, Landroid/app/Activity;->onResume()V

    .line 81
    invoke-direct {p0}, Lcom/gameloft/glf/GL2JNIActivity;->hideSystemBars()V

    .line 82
    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    if-eqz v0, :cond_0

    sget-object v0, Lcom/gameloft/glf/GL2JNIActivity;->e:Lcom/gameloft/glf/GL2JNIView;

    invoke-virtual {v0}, Lcom/gameloft/glf/GL2JNIView;->onResume()V

    .line 83
    :cond_0
    iget-boolean v0, p0, Lcom/gameloft/glf/GL2JNIActivity;->mEngineStarted:Z

    if-eqz v0, :cond_1

    iget-boolean v0, p0, Lcom/gameloft/glf/GL2JNIActivity;->mPaused:Z

    if-eqz v0, :cond_1

    .line 84
    invoke-virtual {p0}, Lcom/gameloft/glf/GL2JNIActivity;->onGameResume()V

    .line 85
    const/4 v0, 0x0

    iput-boolean v0, p0, Lcom/gameloft/glf/GL2JNIActivity;->mPaused:Z

    .line 87
    :cond_1
    return-void
.end method

.method protected onStart()V
    .locals 0

    .line 66
    invoke-super {p0}, Landroid/app/Activity;->onStart()V

    .line 67
    invoke-direct {p0}, Lcom/gameloft/glf/GL2JNIActivity;->startEngine()V

    .line 68
    return-void
.end method

.method public onWindowFocusChanged(Z)V
    .locals 0

    .line 101
    invoke-super {p0, p1}, Landroid/app/Activity;->onWindowFocusChanged(Z)V

    .line 102
    if-eqz p1, :cond_0

    invoke-direct {p0}, Lcom/gameloft/glf/GL2JNIActivity;->hideSystemBars()V

    .line 103
    :cond_0
    return-void
.end method
