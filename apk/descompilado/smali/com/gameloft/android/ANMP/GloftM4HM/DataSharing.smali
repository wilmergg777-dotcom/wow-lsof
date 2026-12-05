.class public final Lcom/gameloft/android/ANMP/GloftM4HM/DataSharing;
.super Ljava/lang/Object;
.source "DataSharing.java"


# static fields
.field private static final PREFS:Ljava/lang/String; = "DataSharing"


# direct methods
.method private constructor <init>()V
    .locals 0

    .line 14
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static deleteSharedValue(Ljava/lang/String;)V
    .locals 3

    .line 36
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/DataSharing;->getContext()Landroid/content/Context;

    move-result-object v0

    const-string v1, "DataSharing"

    const/4 v2, 0x0

    invoke-virtual {v0, v1, v2}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v0

    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object v0

    invoke-interface {v0, p0}, Landroid/content/SharedPreferences$Editor;->remove(Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    move-result-object p0

    invoke-interface {p0}, Landroid/content/SharedPreferences$Editor;->apply()V

    .line 37
    return-void
.end method

.method public static getContext()Landroid/content/Context;
    .locals 1

    .line 19
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/GLUtils/SUtils;->getContext()Landroid/content/Context;

    move-result-object v0

    return-object v0
.end method

.method public static getSharedValue(Ljava/lang/String;)Ljava/lang/String;
    .locals 3

    .line 24
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/DataSharing;->getContext()Landroid/content/Context;

    move-result-object v0

    const-string v1, "DataSharing"

    const/4 v2, 0x0

    invoke-virtual {v0, v1, v2}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v0

    const-string v1, ""

    invoke-interface {v0, p0, v1}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object p0

    return-object p0
.end method

.method public static isSharedValue(Ljava/lang/String;)Z
    .locals 3

    .line 28
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/DataSharing;->getContext()Landroid/content/Context;

    move-result-object v0

    const-string v1, "DataSharing"

    const/4 v2, 0x0

    invoke-virtual {v0, v1, v2}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v0

    invoke-interface {v0, p0}, Landroid/content/SharedPreferences;->contains(Ljava/lang/String;)Z

    move-result p0

    return p0
.end method

.method public static native nativeInit()V
.end method

.method public static setSharedValue(Ljava/lang/String;Ljava/lang/String;)V
    .locals 3

    .line 32
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/DataSharing;->getContext()Landroid/content/Context;

    move-result-object v0

    const-string v1, "DataSharing"

    const/4 v2, 0x0

    invoke-virtual {v0, v1, v2}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v0

    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object v0

    invoke-interface {v0, p0, p1}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    move-result-object p0

    invoke-interface {p0}, Landroid/content/SharedPreferences$Editor;->apply()V

    .line 33
    return-void
.end method
