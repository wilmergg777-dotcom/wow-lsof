.class public final Lcom/apkvision/mc4av/SetupActivity;
.super Landroid/app/Activity;
.source "SetupActivity.java"


# annotations
.annotation system Ldalvik/annotation/MemberClasses;
    value = {
        Lcom/apkvision/mc4av/SetupActivity$CountingInputStream;
    }
.end annotation


# static fields
.field private static final ASSET:Ljava/lang/String; = "gamedata.zip"

.field private static final GAME_ACTIVITY:Ljava/lang/String; = "com.gameloft.android.ANMP.GloftM4HM.MC4"

.field private static final MARKER:Ljava/lang/String; = ".revived_data_v1"

.field private static final PROBE:Ljava/lang/String; = "main.1100.com.gameloft.android.ANMP.GloftM4HM.obb"

.field private static final TAG:Ljava/lang/String; = "MC4"


# instance fields
.field private progress:Landroid/widget/ProgressBar;

.field private status:Landroid/widget/TextView;


# direct methods
.method public constructor <init>()V
    .locals 0

    .line 31
    invoke-direct {p0}, Landroid/app/Activity;-><init>()V

    return-void
.end method

.method static synthetic access$000(Lcom/apkvision/mc4av/SetupActivity;Ljava/io/File;)V
    .locals 0
    .annotation system Ldalvik/annotation/Throws;
        value = {
            Ljava/io/IOException;
        }
    .end annotation

    .line 31
    invoke-direct {p0, p1}, Lcom/apkvision/mc4av/SetupActivity;->extract(Ljava/io/File;)V

    return-void
.end method

.method static synthetic access$100(Lcom/apkvision/mc4av/SetupActivity;)V
    .locals 0

    .line 31
    invoke-direct {p0}, Lcom/apkvision/mc4av/SetupActivity;->startGame()V

    return-void
.end method

.method static synthetic access$200(Lcom/apkvision/mc4av/SetupActivity;)Landroid/widget/TextView;
    .locals 0

    .line 31
    iget-object p0, p0, Lcom/apkvision/mc4av/SetupActivity;->status:Landroid/widget/TextView;

    return-object p0
.end method

.method static synthetic access$300(Lcom/apkvision/mc4av/SetupActivity;)Landroid/widget/ProgressBar;
    .locals 0

    .line 31
    iget-object p0, p0, Lcom/apkvision/mc4av/SetupActivity;->progress:Landroid/widget/ProgressBar;

    return-object p0
.end method

.method private extract(Ljava/io/File;)V
    .locals 11
    .annotation system Ldalvik/annotation/Throws;
        value = {
            Ljava/io/IOException;
        }
    .end annotation

    .line 99
    invoke-virtual {p0}, Lcom/apkvision/mc4av/SetupActivity;->getAssets()Landroid/content/res/AssetManager;

    move-result-object v0

    const-string v1, "gamedata.zip"

    invoke-virtual {v0, v1}, Landroid/content/res/AssetManager;->openFd(Ljava/lang/String;)Landroid/content/res/AssetFileDescriptor;

    move-result-object v0

    invoke-virtual {v0}, Landroid/content/res/AssetFileDescriptor;->getLength()J

    move-result-wide v2

    .line 100
    new-instance v0, Lcom/apkvision/mc4av/SetupActivity$CountingInputStream;

    invoke-virtual {p0}, Lcom/apkvision/mc4av/SetupActivity;->getAssets()Landroid/content/res/AssetManager;

    move-result-object v4

    invoke-virtual {v4, v1}, Landroid/content/res/AssetManager;->open(Ljava/lang/String;)Ljava/io/InputStream;

    move-result-object v1

    invoke-direct {v0, v1}, Lcom/apkvision/mc4av/SetupActivity$CountingInputStream;-><init>(Ljava/io/InputStream;)V

    .line 101
    new-instance v1, Ljava/util/zip/ZipInputStream;

    new-instance v4, Ljava/io/BufferedInputStream;

    const/high16 v5, 0x10000

    invoke-direct {v4, v0, v5}, Ljava/io/BufferedInputStream;-><init>(Ljava/io/InputStream;I)V

    invoke-direct {v1, v4}, Ljava/util/zip/ZipInputStream;-><init>(Ljava/io/InputStream;)V

    .line 102
    new-array v4, v5, [B

    .line 103
    new-instance v5, Ljava/lang/StringBuilder;

    invoke-direct {v5}, Ljava/lang/StringBuilder;-><init>()V

    invoke-virtual {p1}, Ljava/io/File;->getCanonicalPath()Ljava/lang/String;

    move-result-object v6

    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    sget-object v6, Ljava/io/File;->separator:Ljava/lang/String;

    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    invoke-virtual {v5}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v5

    .line 104
    const/4 v6, -0x1

    .line 107
    :goto_0
    :try_start_0
    invoke-virtual {v1}, Ljava/util/zip/ZipInputStream;->getNextEntry()Ljava/util/zip/ZipEntry;

    move-result-object v7

    if-eqz v7, :cond_4

    .line 108
    new-instance v8, Ljava/io/File;

    invoke-virtual {v7}, Ljava/util/zip/ZipEntry;->getName()Ljava/lang/String;

    move-result-object v9

    invoke-direct {v8, p1, v9}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V

    .line 109
    invoke-virtual {v8}, Ljava/io/File;->getCanonicalPath()Ljava/lang/String;

    move-result-object v9

    invoke-virtual {v9, v5}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v9

    if-eqz v9, :cond_3

    .line 112
    invoke-virtual {v7}, Ljava/util/zip/ZipEntry;->isDirectory()Z

    move-result v7

    if-eqz v7, :cond_0

    .line 113
    invoke-virtual {v8}, Ljava/io/File;->mkdirs()Z

    .line 114
    goto :goto_0

    .line 116
    :cond_0
    invoke-virtual {v8}, Ljava/io/File;->getParentFile()Ljava/io/File;

    move-result-object v7

    invoke-virtual {v7}, Ljava/io/File;->mkdirs()Z

    .line 117
    new-instance v7, Ljava/io/FileOutputStream;

    invoke-direct {v7, v8}, Ljava/io/FileOutputStream;-><init>(Ljava/io/File;)V
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_1

    .line 120
    :goto_1
    :try_start_1
    invoke-virtual {v1, v4}, Ljava/util/zip/ZipInputStream;->read([B)I

    move-result v8

    if-lez v8, :cond_1

    const/4 v9, 0x0

    invoke-virtual {v7, v4, v9, v8}, Ljava/io/OutputStream;->write([BII)V
    :try_end_1
    .catchall {:try_start_1 .. :try_end_1} :catchall_0

    goto :goto_1

    .line 122
    :cond_1
    :try_start_2
    invoke-virtual {v7}, Ljava/io/OutputStream;->close()V

    .line 123
    nop

    .line 124
    iget-wide v7, v0, Lcom/apkvision/mc4av/SetupActivity$CountingInputStream;->count:J

    const-wide/16 v9, 0x64

    mul-long/2addr v7, v9

    div-long/2addr v7, v2

    long-to-int v7, v7

    .line 125
    if-eq v7, v6, :cond_2

    .line 126
    nop

    .line 127
    new-instance v6, Lcom/apkvision/mc4av/SetupActivity$2;

    invoke-direct {v6, p0, v7}, Lcom/apkvision/mc4av/SetupActivity$2;-><init>(Lcom/apkvision/mc4av/SetupActivity;I)V

    invoke-virtual {p0, v6}, Lcom/apkvision/mc4av/SetupActivity;->runOnUiThread(Ljava/lang/Runnable;)V

    move v6, v7

    .line 135
    :cond_2
    goto :goto_0

    .line 122
    :catchall_0
    move-exception p1

    invoke-virtual {v7}, Ljava/io/OutputStream;->close()V

    .line 123
    throw p1

    .line 110
    :cond_3
    new-instance p1, Ljava/io/IOException;

    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "percorso non valido nello zip: "

    invoke-virtual {v0, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v7}, Ljava/util/zip/ZipEntry;->getName()Ljava/lang/String;

    move-result-object v2

    invoke-virtual {v0, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-direct {p1, v0}, Ljava/io/IOException;-><init>(Ljava/lang/String;)V

    throw p1
    :try_end_2
    .catchall {:try_start_2 .. :try_end_2} :catchall_1

    .line 137
    :cond_4
    invoke-virtual {v1}, Ljava/util/zip/ZipInputStream;->close()V

    .line 138
    nop

    .line 139
    new-instance v0, Ljava/io/FileOutputStream;

    new-instance v1, Ljava/io/File;

    const-string v2, ".revived_data_v1"

    invoke-direct {v1, p1, v2}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V

    invoke-direct {v0, v1}, Ljava/io/FileOutputStream;-><init>(Ljava/io/File;)V

    invoke-virtual {v0}, Ljava/io/FileOutputStream;->close()V

    .line 140
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "dati del gioco pronti in "

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/Object;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p1

    const-string v0, "MC4"

    invoke-static {v0, p1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    .line 141
    return-void

    .line 137
    :catchall_1
    move-exception p1

    invoke-virtual {v1}, Ljava/util/zip/ZipInputStream;->close()V

    .line 138
    throw p1
.end method

.method private hasBundledData()Z
    .locals 2

    .line 90
    :try_start_0
    invoke-virtual {p0}, Lcom/apkvision/mc4av/SetupActivity;->getAssets()Landroid/content/res/AssetManager;

    move-result-object v0

    const-string v1, "gamedata.zip"

    invoke-virtual {v0, v1}, Landroid/content/res/AssetManager;->open(Ljava/lang/String;)Ljava/io/InputStream;

    move-result-object v0

    .line 91
    invoke-virtual {v0}, Ljava/io/InputStream;->close()V
    :try_end_0
    .catch Ljava/io/IOException; {:try_start_0 .. :try_end_0} :catch_0

    .line 92
    const/4 v0, 0x1

    return v0

    .line 93
    :catch_0
    move-exception v0

    .line 94
    const/4 v0, 0x0

    return v0
.end method

.method private showUi()V
    .locals 4

    new-instance v0, Landroid/widget/ProgressBar;

    const/4 v1, 0x0

    const v2, 0x1010078

    invoke-direct {v0, p0, v1, v2}, Landroid/widget/ProgressBar;-><init>(Landroid/content/Context;Landroid/util/AttributeSet;I)V

    iput-object v0, p0, Lcom/apkvision/mc4av/SetupActivity;->progress:Landroid/widget/ProgressBar;

    new-instance v1, Landroid/widget/TextView;

    invoke-direct {v1, p0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V

    iput-object v1, p0, Lcom/apkvision/mc4av/SetupActivity;->status:Landroid/widget/TextView;

    invoke-static {p0, v0, v1}, Lorg/apkvision/mc4/SetupUi;->create(Landroid/app/Activity;Landroid/widget/ProgressBar;Landroid/widget/TextView;)Landroid/view/View;

    move-result-object v0

    invoke-virtual {p0, v0}, Landroid/app/Activity;->setContentView(Landroid/view/View;)V

    return-void
.end method

.method private startGame()V
    .locals 3

    # MC4 SERVIDOR PRIVADO: puerta de acceso (LoginGate). Si devuelve true,
    # el arranque queda bloqueado hasta que el jugador entre con su cuenta.
    invoke-static {p0}, Lcom/apkvision/mc4av/LoginGate;->bloquearInicio(Lcom/apkvision/mc4av/SetupActivity;)Z

    move-result v2

    if-eqz v2, :cond_mc4_arrancar

    return-void

    :cond_mc4_arrancar
    .line 144
    new-instance v0, Landroid/content/Intent;

    invoke-direct {v0}, Landroid/content/Intent;-><init>()V

    .line 145
    const-string v1, "com.gameloft.android.ANMP.GloftM4HM.MC4"

    invoke-virtual {v0, p0, v1}, Landroid/content/Intent;->setClassName(Landroid/content/Context;Ljava/lang/String;)Landroid/content/Intent;

    .line 146
    const/high16 v1, 0x10000

    invoke-virtual {v0, v1}, Landroid/content/Intent;->addFlags(I)Landroid/content/Intent;

    .line 147
    invoke-virtual {p0, v0}, Lcom/apkvision/mc4av/SetupActivity;->startActivity(Landroid/content/Intent;)V

    .line 148
    invoke-virtual {p0}, Lcom/apkvision/mc4av/SetupActivity;->finish()V

    .line 149
    const/4 v0, 0x0

    invoke-virtual {p0, v0, v0}, Lcom/apkvision/mc4av/SetupActivity;->overridePendingTransition(II)V

    .line 150
    return-void
.end method


# virtual methods
.method protected onCreate(Landroid/os/Bundle;)V
    .locals 3

    .line 44
    invoke-super {p0, p1}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V

    .line 45
    const/4 p1, 0x0

    invoke-virtual {p0, p1}, Lcom/apkvision/mc4av/SetupActivity;->getExternalFilesDir(Ljava/lang/String;)Ljava/io/File;

    move-result-object p1

    .line 46
    if-nez p1, :cond_0

    .line 47
    invoke-direct {p0}, Lcom/apkvision/mc4av/SetupActivity;->showUi()V

    .line 48
    iget-object p1, p0, Lcom/apkvision/mc4av/SetupActivity;->status:Landroid/widget/TextView;

    const-string v0, "Storage not available."

    invoke-virtual {p1, v0}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    .line 49
    return-void

    .line 51
    :cond_0
    new-instance v0, Ljava/io/File;

    const-string v1, ".revived_data_v1"

    invoke-direct {v0, p1, v1}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V

    invoke-virtual {v0}, Ljava/io/File;->exists()Z

    move-result v0

    .line 52
    if-nez v0, :cond_2

    invoke-direct {p0}, Lcom/apkvision/mc4av/SetupActivity;->hasBundledData()Z

    move-result v1

    if-nez v1, :cond_1

    goto :goto_0

    .line 61
    :cond_1
    invoke-direct {p0}, Lcom/apkvision/mc4av/SetupActivity;->showUi()V

    .line 62
    invoke-virtual {p0}, Lcom/apkvision/mc4av/SetupActivity;->getWindow()Landroid/view/Window;

    move-result-object v0

    const/16 v1, 0x80

    invoke-virtual {v0, v1}, Landroid/view/Window;->addFlags(I)V

    .line 63
    new-instance v0, Ljava/lang/Thread;

    new-instance v1, Lcom/apkvision/mc4av/SetupActivity$1;

    invoke-direct {v1, p0, p1}, Lcom/apkvision/mc4av/SetupActivity$1;-><init>(Lcom/apkvision/mc4av/SetupActivity;Ljava/io/File;)V

    const-string p1, "RevivedSetup"

    invoke-direct {v0, v1, p1}, Ljava/lang/Thread;-><init>(Ljava/lang/Runnable;Ljava/lang/String;)V

    .line 85
    invoke-virtual {v0}, Ljava/lang/Thread;->start()V

    .line 86
    return-void

    .line 53
    :cond_2
    :goto_0
    if-nez v0, :cond_4

    new-instance v0, Ljava/io/File;

    const-string v1, "main.1100.com.gameloft.android.ANMP.GloftM4HM.obb"

    invoke-direct {v0, p1, v1}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V

    invoke-virtual {v0}, Ljava/io/File;->exists()Z

    move-result v0

    if-eqz v0, :cond_3

    goto :goto_1

    .line 56
    :cond_3
    invoke-direct {p0}, Lcom/apkvision/mc4av/SetupActivity;->showUi()V

    .line 57
    iget-object v0, p0, Lcom/apkvision/mc4av/SetupActivity;->status:Landroid/widget/TextView;

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "Game files not found.\nCopy them to "

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {p1}, Ljava/io/File;->getAbsolutePath()Ljava/lang/String;

    move-result-object p1

    invoke-virtual {v1, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p1

    invoke-virtual {v0, p1}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    goto :goto_2

    .line 54
    :cond_4
    :goto_1
    invoke-direct {p0}, Lcom/apkvision/mc4av/SetupActivity;->startGame()V

    .line 59
    :goto_2
    return-void
.end method
