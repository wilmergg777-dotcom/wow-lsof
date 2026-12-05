.class public final Lcom/gameloft/android/ANMP/GloftM4HM/iab/InAppBilling;
.super Ljava/lang/Object;
.source "InAppBilling.java"


# static fields
.field private static sInitialized:Z


# direct methods
.method private constructor <init>()V
    .locals 0

    .line 16
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static GetState()I
    .locals 1

    .line 34
    const/4 v0, 0x0

    return v0
.end method

.method public static getData(Landroid/os/Bundle;)Landroid/os/Bundle;
    .locals 0

    .line 38
    return-object p0
.end method

.method public static getTotalItems()I
    .locals 1

    .line 30
    const/4 v0, 0x0

    return v0
.end method

.method public static init(Landroid/content/Context;)V
    .locals 1

    .line 24
    sget-boolean v0, Lcom/gameloft/android/ANMP/GloftM4HM/iab/InAppBilling;->sInitialized:Z

    if-eqz v0, :cond_0

    return-void

    .line 25
    :cond_0
    invoke-static {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/iab/InAppBilling;->nativeInit(Landroid/content/Context;)V

    .line 26
    const/4 p0, 0x1

    sput-boolean p0, Lcom/gameloft/android/ANMP/GloftM4HM/iab/InAppBilling;->sInitialized:Z

    .line 27
    return-void
.end method

.method public static native nativeInit(Landroid/content/Context;)V
.end method

.method public static native nativeSendData(Landroid/os/Bundle;)Landroid/os/Bundle;
.end method

.method public static native nativeSetContext(Landroid/content/Context;)V
.end method

.method public static native nativeSetIABObject(Lcom/gameloft/android/ANMP/GloftM4HM/iab/InAppBilling;)V
.end method
