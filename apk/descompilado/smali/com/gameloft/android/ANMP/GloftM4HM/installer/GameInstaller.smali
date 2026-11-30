.class public final Lcom/gameloft/android/ANMP/GloftM4HM/installer/GameInstaller;
.super Ljava/lang/Object;
.source "GameInstaller.java"


# static fields
.field public static mPreferencesName:Ljava/lang/String;


# direct methods
.method static constructor <clinit>()V
    .locals 1

    .line 9
    const-string v0, "MC4Prefs"

    sput-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/installer/GameInstaller;->mPreferencesName:Ljava/lang/String;

    return-void
.end method

.method private constructor <init>()V
    .locals 0

    .line 11
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static native initNative()V
.end method

.method public static native nativeStart()V
.end method

.method public static startGame()V
    .locals 0

    .line 17
    return-void
.end method


# virtual methods
.method public native getPublicKey()V
.end method
