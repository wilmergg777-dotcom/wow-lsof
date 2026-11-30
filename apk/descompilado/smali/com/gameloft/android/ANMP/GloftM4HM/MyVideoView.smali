.class public final Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;
.super Landroid/app/Activity;
.source "MyVideoView.java"

# interfaces
.implements Landroid/view/SurfaceHolder$Callback;


# static fields
.field public static final DONE:Ljava/lang/String; = "VideoDone"

.field private static final SRT_LANG:[[Ljava/lang/String;

.field private static final SRT_TIME:Ljava/util/regex/Pattern;

.field private static final TAG:Ljava/lang/String; = "MC4"

.field private static sCompleted:Z

.field private static sZip:Ljava/lang/String;


# instance fields
.field private mDone:Z

.field private final mHandler:Landroid/os/Handler;

.field private mLogo:Z

.field private mObb:Ljava/io/RandomAccessFile;

.field private mPlayer:Landroid/media/MediaPlayer;

.field private mPrepared:Z

.field private final mSrtText:Ljava/util/ArrayList;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/ArrayList<",
            "Ljava/lang/String;",
            ">;"
        }
    .end annotation
.end field

.field private final mSrtTimes:Ljava/util/ArrayList;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/ArrayList<",
            "[I>;"
        }
    .end annotation
.end field

.field private mSubtitle:Landroid/widget/TextView;

.field private final mSubtitleTick:Ljava/lang/Runnable;

.field private mView:Landroid/view/SurfaceView;


# direct methods
.method static constructor <clinit>()V
    .locals 13

    .line 50
    const-string v0, "it"

    const-string v1, "_italian"

    filled-new-array {v0, v1}, [Ljava/lang/String;

    move-result-object v2

    const-string v0, "en"

    const-string v1, "_English"

    filled-new-array {v0, v1}, [Ljava/lang/String;

    move-result-object v3

    const-string v0, "fr"

    const-string v1, "_french"

    filled-new-array {v0, v1}, [Ljava/lang/String;

    move-result-object v4

    const-string v0, "de"

    const-string v1, "_german"

    filled-new-array {v0, v1}, [Ljava/lang/String;

    move-result-object v5

    const-string v0, "es"

    const-string v1, "_spanish"

    filled-new-array {v0, v1}, [Ljava/lang/String;

    move-result-object v6

    const-string v0, "pt"

    const-string v1, "_brazilian"

    filled-new-array {v0, v1}, [Ljava/lang/String;

    move-result-object v7

    const-string v0, "ru"

    const-string v1, "_russian"

    filled-new-array {v0, v1}, [Ljava/lang/String;

    move-result-object v8

    const-string v0, "tr"

    const-string v1, "_turkish"

    filled-new-array {v0, v1}, [Ljava/lang/String;

    move-result-object v9

    const-string v0, "ja"

    const-string v1, "_japanese"

    filled-new-array {v0, v1}, [Ljava/lang/String;

    move-result-object v10

    const-string v0, "ko"

    const-string v1, "_korean"

    filled-new-array {v0, v1}, [Ljava/lang/String;

    move-result-object v11

    const-string v0, "zh"

    const-string v1, "_chinese"

    filled-new-array {v0, v1}, [Ljava/lang/String;

    move-result-object v12

    filled-new-array/range {v2 .. v12}, [[Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->SRT_LANG:[[Ljava/lang/String;

    .line 55
    const-string v0, "(\\d+):(\\d+):(\\d+)[,.](\\d+)\\s*-->\\s*(\\d+):(\\d+):(\\d+)[,.](\\d+)"

    invoke-static {v0}, Ljava/util/regex/Pattern;->compile(Ljava/lang/String;)Ljava/util/regex/Pattern;

    move-result-object v0

    sput-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->SRT_TIME:Ljava/util/regex/Pattern;

    .line 58
    const-string v0, ""

    sput-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->sZip:Ljava/lang/String;

    return-void
.end method

.method public constructor <init>()V
    .locals 2

    .line 45
    invoke-direct {p0}, Landroid/app/Activity;-><init>()V

    .line 65
    new-instance v0, Ljava/util/ArrayList;

    invoke-direct {v0}, Ljava/util/ArrayList;-><init>()V

    iput-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSrtTimes:Ljava/util/ArrayList;

    .line 66
    new-instance v0, Ljava/util/ArrayList;

    invoke-direct {v0}, Ljava/util/ArrayList;-><init>()V

    iput-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSrtText:Ljava/util/ArrayList;

    .line 67
    new-instance v0, Landroid/os/Handler;

    invoke-static {}, Landroid/os/Looper;->getMainLooper()Landroid/os/Looper;

    move-result-object v1

    invoke-direct {v0, v1}, Landroid/os/Handler;-><init>(Landroid/os/Looper;)V

    iput-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mHandler:Landroid/os/Handler;

    .line 68
    new-instance v0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;

    invoke-direct {v0, p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;-><init>(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)V

    iput-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSubtitleTick:Ljava/lang/Runnable;

    .line 84
    const/4 v0, 0x1

    iput-boolean v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mLogo:Z

    return-void
.end method

.method public static native Init()V
.end method

.method public static native SetFinished()V
.end method

.method static synthetic access$000(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Landroid/media/MediaPlayer;
    .locals 0

    .line 45
    iget-object p0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    return-object p0
.end method

.method static synthetic access$100(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Z
    .locals 0

    .line 45
    iget-boolean p0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mDone:Z

    return p0
.end method

.method static synthetic access$200(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Ljava/util/ArrayList;
    .locals 0

    .line 45
    iget-object p0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSrtTimes:Ljava/util/ArrayList;

    return-object p0
.end method

.method static synthetic access$300(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Ljava/util/ArrayList;
    .locals 0

    .line 45
    iget-object p0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSrtText:Ljava/util/ArrayList;

    return-object p0
.end method

.method static synthetic access$400(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Landroid/widget/TextView;
    .locals 0

    .line 45
    iget-object p0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSubtitle:Landroid/widget/TextView;

    return-object p0
.end method

.method static synthetic access$500(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Landroid/os/Handler;
    .locals 0

    .line 45
    iget-object p0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mHandler:Landroid/os/Handler;

    return-object p0
.end method

.method static synthetic access$602(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;Z)Z
    .locals 0

    .line 45
    iput-boolean p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPrepared:Z

    return p1
.end method

.method static synthetic access$700(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Ljava/lang/Runnable;
    .locals 0

    .line 45
    iget-object p0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSubtitleTick:Ljava/lang/Runnable;

    return-object p0
.end method

.method static synthetic access$800(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;II)V
    .locals 0

    .line 45
    invoke-direct {p0, p1, p2}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->fitVideo(II)V

    return-void
.end method

.method static synthetic access$900(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)V
    .locals 0

    .line 45
    invoke-direct {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->done()V

    return-void
.end method

.method private done()V
    .locals 3

    .line 310
    iget-boolean v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mDone:Z

    if-eqz v0, :cond_0

    return-void

    .line 311
    :cond_0
    const/4 v0, 0x1

    iput-boolean v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mDone:Z

    .line 312
    sput-boolean v0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->sCompleted:Z

    .line 313
    iget-object v1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mHandler:Landroid/os/Handler;

    iget-object v2, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSubtitleTick:Ljava/lang/Runnable;

    invoke-virtual {v1, v2}, Landroid/os/Handler;->removeCallbacks(Ljava/lang/Runnable;)V

    .line 314
    iget-object v1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    if-eqz v1, :cond_1

    .line 315
    iget-object v1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    invoke-virtual {v1}, Landroid/media/MediaPlayer;->release()V

    .line 316
    const/4 v1, 0x0

    iput-object v1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    .line 319
    :cond_1
    :try_start_0
    iget-object v1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mObb:Ljava/io/RandomAccessFile;

    if-eqz v1, :cond_2

    iget-object v1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mObb:Ljava/io/RandomAccessFile;

    invoke-virtual {v1}, Ljava/io/RandomAccessFile;->close()V
    :try_end_0
    .catch Ljava/io/IOException; {:try_start_0 .. :try_end_0} :catch_0

    .line 321
    :cond_2
    goto :goto_0

    .line 320
    :catch_0
    move-exception v1

    .line 322
    :goto_0
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->SetFinished()V

    .line 323
    new-instance v1, Landroid/content/Intent;

    invoke-direct {v1}, Landroid/content/Intent;-><init>()V

    const-string v2, "VideoDone"

    invoke-virtual {v1, v2, v0}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Z)Landroid/content/Intent;

    move-result-object v0

    const/4 v1, -0x1

    invoke-virtual {p0, v1, v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->setResult(ILandroid/content/Intent;)V

    .line 324
    invoke-virtual {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->finish()V

    .line 325
    return-void
.end method

.method static findStored(Ljava/io/RandomAccessFile;Ljava/lang/String;)[J
    .locals 20
    .annotation system Ldalvik/annotation/Throws;
        value = {
            Ljava/io/IOException;
        }
    .end annotation

    .line 332
    move-object/from16 v0, p0

    invoke-virtual {v0}, Ljava/io/RandomAccessFile;->length()J

    move-result-wide v1

    .line 333
    const-wide/32 v3, 0x10015

    invoke-static {v1, v2, v3, v4}, Ljava/lang/Math;->min(JJ)J

    move-result-wide v3

    long-to-int v3, v3

    .line 334
    new-array v4, v3, [B

    .line 335
    int-to-long v5, v3

    sub-long/2addr v1, v5

    invoke-virtual {v0, v1, v2}, Ljava/io/RandomAccessFile;->seek(J)V

    .line 336
    invoke-virtual {v0, v4}, Ljava/io/RandomAccessFile;->readFully([B)V

    .line 337
    invoke-static {v4}, Ljava/nio/ByteBuffer;->wrap([B)Ljava/nio/ByteBuffer;

    move-result-object v1

    sget-object v2, Ljava/nio/ByteOrder;->LITTLE_ENDIAN:Ljava/nio/ByteOrder;

    invoke-virtual {v1, v2}, Ljava/nio/ByteBuffer;->order(Ljava/nio/ByteOrder;)Ljava/nio/ByteBuffer;

    move-result-object v1

    .line 338
    nop

    .line 339
    add-int/lit8 v3, v3, -0x16

    :goto_0
    if-ltz v3, :cond_1

    .line 340
    invoke-virtual {v1, v3}, Ljava/nio/ByteBuffer;->getInt(I)I

    move-result v2

    const v4, 0x6054b50

    if-ne v2, v4, :cond_0

    .line 341
    nop

    .line 342
    goto :goto_1

    .line 339
    :cond_0
    add-int/lit8 v3, v3, -0x1

    goto :goto_0

    :cond_1
    const/4 v3, -0x1

    .line 345
    :goto_1
    const/4 v2, 0x0

    if-gez v3, :cond_2

    return-object v2

    .line 346
    :cond_2
    add-int/lit8 v4, v3, 0xc

    invoke-virtual {v1, v4}, Ljava/nio/ByteBuffer;->getInt(I)I

    move-result v4

    int-to-long v4, v4

    const-wide v6, 0xffffffffL

    and-long/2addr v4, v6

    .line 347
    add-int/lit8 v3, v3, 0x10

    invoke-virtual {v1, v3}, Ljava/nio/ByteBuffer;->getInt(I)I

    move-result v1

    int-to-long v8, v1

    and-long/2addr v8, v6

    .line 348
    long-to-int v1, v4

    new-array v3, v1, [B

    .line 349
    invoke-virtual {v0, v8, v9}, Ljava/io/RandomAccessFile;->seek(J)V

    .line 350
    invoke-virtual {v0, v3}, Ljava/io/RandomAccessFile;->readFully([B)V

    .line 351
    invoke-static {v3}, Ljava/nio/ByteBuffer;->wrap([B)Ljava/nio/ByteBuffer;

    move-result-object v4

    sget-object v5, Ljava/nio/ByteOrder;->LITTLE_ENDIAN:Ljava/nio/ByteOrder;

    invoke-virtual {v4, v5}, Ljava/nio/ByteBuffer;->order(Ljava/nio/ByteOrder;)Ljava/nio/ByteBuffer;

    move-result-object v4

    .line 352
    const-string v5, "UTF-8"

    move-object/from16 v8, p1

    invoke-virtual {v8, v5}, Ljava/lang/String;->getBytes(Ljava/lang/String;)[B

    move-result-object v5

    .line 353
    const/4 v9, 0x0

    :goto_2
    add-int/lit8 v10, v9, 0x2e

    if-gt v10, v1, :cond_5

    invoke-virtual {v4, v9}, Ljava/nio/ByteBuffer;->getInt(I)I

    move-result v11

    const v12, 0x2014b50

    if-ne v11, v12, :cond_5

    .line 354
    add-int/lit8 v11, v9, 0xa

    invoke-virtual {v4, v11}, Ljava/nio/ByteBuffer;->getShort(I)S

    move-result v11

    const v12, 0xffff

    and-int/2addr v11, v12

    .line 355
    add-int/lit8 v13, v9, 0x14

    invoke-virtual {v4, v13}, Ljava/nio/ByteBuffer;->getInt(I)I

    move-result v13

    int-to-long v13, v13

    and-long/2addr v13, v6

    .line 356
    add-int/lit8 v15, v9, 0x1c

    invoke-virtual {v4, v15}, Ljava/nio/ByteBuffer;->getShort(I)S

    move-result v15

    and-int/2addr v15, v12

    move-object/from16 v16, v2

    add-int/lit8 v2, v9, 0x1e

    invoke-virtual {v4, v2}, Ljava/nio/ByteBuffer;->getShort(I)S

    move-result v2

    and-int/2addr v2, v12

    move-wide/from16 v17, v6

    add-int/lit8 v6, v9, 0x20

    invoke-virtual {v4, v6}, Ljava/nio/ByteBuffer;->getShort(I)S

    move-result v6

    and-int/2addr v6, v12

    .line 357
    add-int/lit8 v7, v9, 0x2a

    invoke-virtual {v4, v7}, Ljava/nio/ByteBuffer;->getInt(I)I

    move-result v7

    move/from16 v19, v9

    const/16 p1, 0x0

    int-to-long v8, v7

    and-long v7, v8, v17

    .line 358
    array-length v9, v5

    if-ne v15, v9, :cond_4

    invoke-static {v3, v10, v5}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->regionEquals([BI[B)Z

    move-result v9

    if-eqz v9, :cond_4

    .line 359
    if-eqz v11, :cond_3

    return-object v16

    .line 360
    :cond_3
    const/16 v1, 0x1e

    new-array v1, v1, [B

    .line 361
    invoke-virtual {v0, v7, v8}, Ljava/io/RandomAccessFile;->seek(J)V

    .line 362
    invoke-virtual {v0, v1}, Ljava/io/RandomAccessFile;->readFully([B)V

    .line 363
    invoke-static {v1}, Ljava/nio/ByteBuffer;->wrap([B)Ljava/nio/ByteBuffer;

    move-result-object v0

    sget-object v1, Ljava/nio/ByteOrder;->LITTLE_ENDIAN:Ljava/nio/ByteOrder;

    invoke-virtual {v0, v1}, Ljava/nio/ByteBuffer;->order(Ljava/nio/ByteOrder;)Ljava/nio/ByteBuffer;

    move-result-object v0

    .line 364
    const-wide/16 v1, 0x1e

    add-long/2addr v7, v1

    const/16 v1, 0x1a

    invoke-virtual {v0, v1}, Ljava/nio/ByteBuffer;->getShort(I)S

    move-result v1

    and-int/2addr v1, v12

    int-to-long v1, v1

    add-long/2addr v7, v1

    const/16 v1, 0x1c

    invoke-virtual {v0, v1}, Ljava/nio/ByteBuffer;->getShort(I)S

    move-result v0

    and-int/2addr v0, v12

    int-to-long v0, v0

    add-long/2addr v7, v0

    .line 365
    const/4 v0, 0x2

    new-array v0, v0, [J

    aput-wide v7, v0, p1

    const/4 v1, 0x1

    aput-wide v13, v0, v1

    return-object v0

    .line 367
    :cond_4
    add-int/lit8 v15, v15, 0x2e

    add-int/2addr v15, v2

    add-int/2addr v15, v6

    add-int v9, v19, v15

    .line 368
    move-object/from16 v2, v16

    move-wide/from16 v6, v17

    goto/16 :goto_2

    .line 353
    :cond_5
    move-object/from16 v16, v2

    .line 369
    return-object v16
.end method

.method private fitVideo(II)V
    .locals 10

    .line 206
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mView:Landroid/view/SurfaceView;

    invoke-virtual {v0}, Landroid/view/SurfaceView;->getParent()Landroid/view/ViewParent;

    move-result-object v0

    check-cast v0, Landroid/view/View;

    .line 207
    invoke-virtual {v0}, Landroid/view/View;->getWidth()I

    move-result v1

    invoke-virtual {v0}, Landroid/view/View;->getHeight()I

    move-result v0

    .line 208
    if-lez p1, :cond_2

    if-lez p2, :cond_2

    if-lez v1, :cond_2

    if-gtz v0, :cond_0

    goto :goto_1

    .line 209
    :cond_0
    iget-object v2, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mView:Landroid/view/SurfaceView;

    invoke-virtual {v2}, Landroid/view/SurfaceView;->getLayoutParams()Landroid/view/ViewGroup$LayoutParams;

    move-result-object v2

    check-cast v2, Landroid/widget/FrameLayout$LayoutParams;

    .line 210
    int-to-long v3, v1

    int-to-long v5, p2

    mul-long/2addr v3, v5

    int-to-long v7, v0

    int-to-long p1, p1

    mul-long/2addr v7, p1

    cmp-long v9, v3, v7

    if-lez v9, :cond_1

    .line 211
    div-long/2addr v7, v5

    long-to-int p1, v7

    iput p1, v2, Landroid/widget/FrameLayout$LayoutParams;->width:I

    .line 212
    iput v0, v2, Landroid/widget/FrameLayout$LayoutParams;->height:I

    goto :goto_0

    .line 214
    :cond_1
    iput v1, v2, Landroid/widget/FrameLayout$LayoutParams;->width:I

    .line 215
    div-long/2addr v3, p1

    long-to-int p1, v3

    iput p1, v2, Landroid/widget/FrameLayout$LayoutParams;->height:I

    .line 217
    :goto_0
    iget-object p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mView:Landroid/view/SurfaceView;

    invoke-virtual {p1, v2}, Landroid/view/SurfaceView;->setLayoutParams(Landroid/view/ViewGroup$LayoutParams;)V

    .line 218
    return-void

    .line 208
    :cond_2
    :goto_1
    return-void
.end method

.method public static isVideoCompleted()I
    .locals 1

    .line 99
    sget-boolean v0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->sCompleted:Z

    return v0
.end method

.method private loadSubtitles(Ljava/lang/String;Ljava/lang/String;)V
    .locals 12

    .line 222
    const-string v0, "video: sottotitoli "

    const-string v1, ".mp4"

    invoke-virtual {p1, v1}, Ljava/lang/String;->endsWith(Ljava/lang/String;)Z

    move-result v1

    const/4 v2, 0x0

    if-eqz v1, :cond_0

    invoke-virtual {p1}, Ljava/lang/String;->length()I

    move-result v1

    add-int/lit8 v1, v1, -0x4

    invoke-virtual {p1, v2, v1}, Ljava/lang/String;->substring(II)Ljava/lang/String;

    move-result-object v1

    goto :goto_0

    :cond_0
    move-object v1, p1

    .line 223
    :goto_0
    new-instance v3, Ljava/util/ArrayList;

    invoke-direct {v3}, Ljava/util/ArrayList;-><init>()V

    .line 224
    if-eqz p2, :cond_1

    invoke-virtual {p2}, Ljava/lang/String;->isEmpty()Z

    move-result v4

    if-nez v4, :cond_1

    invoke-virtual {v3, p2}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z

    .line 225
    :cond_1
    invoke-static {}, Ljava/util/Locale;->getDefault()Ljava/util/Locale;

    move-result-object p2

    invoke-virtual {p2}, Ljava/util/Locale;->getLanguage()Ljava/lang/String;

    move-result-object p2

    .line 226
    sget-object v4, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->SRT_LANG:[[Ljava/lang/String;

    array-length v5, v4

    move v6, v2

    :goto_1
    const/4 v7, 0x1

    if-ge v6, v5, :cond_3

    aget-object v8, v4, v6

    .line 227
    aget-object v9, v8, v2

    invoke-virtual {v9, p2}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v9

    if-eqz v9, :cond_2

    aget-object v7, v8, v7

    invoke-virtual {v3, v7}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z

    .line 226
    :cond_2
    add-int/lit8 v6, v6, 0x1

    goto :goto_1

    .line 228
    :cond_3
    const-string p2, "_English"

    invoke-virtual {v3, p2}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z

    .line 229
    invoke-virtual {v3}, Ljava/util/ArrayList;->iterator()Ljava/util/Iterator;

    move-result-object p2

    :cond_4
    :goto_2
    invoke-interface {p2}, Ljava/util/Iterator;->hasNext()Z

    move-result v3

    const-string v4, "MC4"

    if-eqz v3, :cond_6

    invoke-interface {p2}, Ljava/util/Iterator;->next()Ljava/lang/Object;

    move-result-object v3

    check-cast v3, Ljava/lang/String;

    .line 230
    new-instance v5, Ljava/lang/StringBuilder;

    invoke-direct {v5}, Ljava/lang/StringBuilder;-><init>()V

    invoke-virtual {v5, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    invoke-virtual {v5, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    const-string v5, ".srt"

    invoke-virtual {v3, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    .line 232
    :try_start_0
    iget-object v5, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mObb:Ljava/io/RandomAccessFile;

    invoke-static {v5, v3}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->findStored(Ljava/io/RandomAccessFile;Ljava/lang/String;)[J

    move-result-object v5

    .line 233
    if-eqz v5, :cond_4

    aget-wide v8, v5, v7

    const-wide/32 v10, 0x100000

    cmp-long v6, v8, v10

    if-lez v6, :cond_5

    goto :goto_2

    .line 234
    :cond_5
    aget-wide v8, v5, v7

    long-to-int v6, v8

    new-array v6, v6, [B

    .line 235
    iget-object v8, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mObb:Ljava/io/RandomAccessFile;

    aget-wide v9, v5, v2

    invoke-virtual {v8, v9, v10}, Ljava/io/RandomAccessFile;->seek(J)V

    .line 236
    iget-object v5, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mObb:Ljava/io/RandomAccessFile;

    invoke-virtual {v5, v6}, Ljava/io/RandomAccessFile;->readFully([B)V

    .line 237
    new-instance v5, Ljava/lang/String;

    sget-object v8, Ljava/nio/charset/StandardCharsets;->UTF_8:Ljava/nio/charset/Charset;

    invoke-direct {v5, v6, v8}, Ljava/lang/String;-><init>([BLjava/nio/charset/Charset;)V

    invoke-direct {p0, v5}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->parseSrt(Ljava/lang/String;)V

    .line 238
    new-instance v5, Ljava/lang/StringBuilder;

    invoke-direct {v5}, Ljava/lang/StringBuilder;-><init>()V

    invoke-virtual {v5, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    invoke-virtual {v5, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    const-string v6, ", "

    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    iget-object v6, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSrtText:Ljava/util/ArrayList;

    invoke-virtual {v6}, Ljava/util/ArrayList;->size()I

    move-result v6

    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    move-result-object v5

    const-string v6, " battute"

    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    invoke-virtual {v5}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v5

    invoke-static {v4, v5}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    :try_end_0
    .catch Ljava/io/IOException; {:try_start_0 .. :try_end_0} :catch_0

    .line 239
    return-void

    .line 240
    :catch_0
    move-exception v5

    .line 241
    new-instance v6, Ljava/lang/StringBuilder;

    invoke-direct {v6}, Ljava/lang/StringBuilder;-><init>()V

    invoke-virtual {v6, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v6

    invoke-virtual {v6, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    const-string v6, ": "

    invoke-virtual {v3, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/Object;)Ljava/lang/StringBuilder;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v3

    invoke-static {v4, v3}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    .line 243
    goto/16 :goto_2

    .line 244
    :cond_6
    new-instance p2, Ljava/lang/StringBuilder;

    invoke-direct {p2}, Ljava/lang/StringBuilder;-><init>()V

    const-string v0, "video: nessun sottotitolo per "

    invoke-virtual {p2, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p2

    invoke-virtual {p2, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p1

    invoke-static {v4, p1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    .line 245
    return-void
.end method

.method public static native nativeGetInvalidBackMsg()Ljava/lang/String;
.end method

.method private open(Ljava/lang/String;)Z
    .locals 9

    .line 161
    const-string v1, "MC4"

    const/4 v2, 0x0

    :try_start_0
    new-instance v0, Ljava/io/RandomAccessFile;

    new-instance v3, Ljava/io/File;

    sget-object v4, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->sZip:Ljava/lang/String;

    invoke-direct {v3, v4}, Ljava/io/File;-><init>(Ljava/lang/String;)V

    const-string v4, "r"

    invoke-direct {v0, v3, v4}, Ljava/io/RandomAccessFile;-><init>(Ljava/io/File;Ljava/lang/String;)V

    iput-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mObb:Ljava/io/RandomAccessFile;

    .line 162
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mObb:Ljava/io/RandomAccessFile;

    invoke-static {v0, p1}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->findStored(Ljava/io/RandomAccessFile;Ljava/lang/String;)[J

    move-result-object v0

    .line 163
    if-nez v0, :cond_0

    .line 164
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v3, "video "

    invoke-virtual {v0, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    const-string v0, " non trovato in "

    invoke-virtual {p1, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    sget-object v0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->sZip:Ljava/lang/String;

    invoke-virtual {p1, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p1

    invoke-static {v1, p1}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    .line 165
    return v2

    .line 167
    :cond_0
    new-instance p1, Landroid/media/MediaPlayer;

    invoke-direct {p1}, Landroid/media/MediaPlayer;-><init>()V

    iput-object p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    .line 168
    iget-object v3, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    iget-object p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mObb:Ljava/io/RandomAccessFile;

    invoke-virtual {p1}, Ljava/io/RandomAccessFile;->getFD()Ljava/io/FileDescriptor;

    move-result-object v4

    aget-wide v5, v0, v2

    const/4 p1, 0x1

    aget-wide v7, v0, p1

    invoke-virtual/range {v3 .. v8}, Landroid/media/MediaPlayer;->setDataSource(Ljava/io/FileDescriptor;JJ)V

    .line 169
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    new-instance v3, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$2;

    invoke-direct {v3, p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$2;-><init>(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)V

    invoke-virtual {v0, v3}, Landroid/media/MediaPlayer;->setOnPreparedListener(Landroid/media/MediaPlayer$OnPreparedListener;)V

    .line 177
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    new-instance v3, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$3;

    invoke-direct {v3, p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$3;-><init>(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)V

    invoke-virtual {v0, v3}, Landroid/media/MediaPlayer;->setOnVideoSizeChangedListener(Landroid/media/MediaPlayer$OnVideoSizeChangedListener;)V

    .line 183
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    new-instance v3, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$4;

    invoke-direct {v3, p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$4;-><init>(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)V

    invoke-virtual {v0, v3}, Landroid/media/MediaPlayer;->setOnCompletionListener(Landroid/media/MediaPlayer$OnCompletionListener;)V

    .line 189
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    new-instance v3, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$5;

    invoke-direct {v3, p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$5;-><init>(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)V

    invoke-virtual {v0, v3}, Landroid/media/MediaPlayer;->setOnErrorListener(Landroid/media/MediaPlayer$OnErrorListener;)V
    :try_end_0
    .catch Ljava/io/IOException; {:try_start_0 .. :try_end_0} :catch_0

    .line 197
    return p1

    .line 198
    :catch_0
    move-exception v0

    move-object p1, v0

    .line 199
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v3, "video: "

    invoke-virtual {v0, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/Object;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p1

    invoke-static {v1, p1}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;)I

    .line 200
    return v2
.end method

.method private parseSrt(Ljava/lang/String;)V
    .locals 7

    .line 249
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSrtTimes:Ljava/util/ArrayList;

    invoke-virtual {v0}, Ljava/util/ArrayList;->clear()V

    .line 250
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSrtText:Ljava/util/ArrayList;

    invoke-virtual {v0}, Ljava/util/ArrayList;->clear()V

    .line 251
    const-string v0, "\ufeff"

    const-string v1, ""

    invoke-virtual {p1, v0, v1}, Ljava/lang/String;->replace(Ljava/lang/CharSequence;Ljava/lang/CharSequence;)Ljava/lang/String;

    move-result-object p1

    const-string v0, "\r"

    invoke-virtual {p1, v0, v1}, Ljava/lang/String;->replace(Ljava/lang/CharSequence;Ljava/lang/CharSequence;)Ljava/lang/String;

    move-result-object p1

    const-string v0, "\n"

    invoke-virtual {p1, v0}, Ljava/lang/String;->split(Ljava/lang/String;)[Ljava/lang/String;

    move-result-object p1

    .line 252
    const/4 v0, 0x0

    :goto_0
    array-length v1, p1

    if-ge v0, v1, :cond_3

    .line 253
    sget-object v1, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->SRT_TIME:Ljava/util/regex/Pattern;

    aget-object v2, p1, v0

    invoke-virtual {v1, v2}, Ljava/util/regex/Pattern;->matcher(Ljava/lang/CharSequence;)Ljava/util/regex/Matcher;

    move-result-object v1

    .line 254
    invoke-virtual {v1}, Ljava/util/regex/Matcher;->find()Z

    move-result v2

    const/4 v3, 0x1

    if-nez v2, :cond_0

    goto :goto_2

    .line 255
    :cond_0
    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V

    .line 256
    :goto_1
    add-int/lit8 v4, v0, 0x1

    array-length v5, p1

    if-ge v4, v5, :cond_2

    aget-object v5, p1, v4

    invoke-virtual {v5}, Ljava/lang/String;->trim()Ljava/lang/String;

    move-result-object v5

    invoke-virtual {v5}, Ljava/lang/String;->isEmpty()Z

    move-result v5

    if-nez v5, :cond_2

    .line 257
    invoke-virtual {v2}, Ljava/lang/StringBuilder;->length()I

    move-result v0

    if-lez v0, :cond_1

    const/16 v0, 0xa

    invoke-virtual {v2, v0}, Ljava/lang/StringBuilder;->append(C)Ljava/lang/StringBuilder;

    .line 258
    :cond_1
    aget-object v0, p1, v4

    invoke-virtual {v0}, Ljava/lang/String;->trim()Ljava/lang/String;

    move-result-object v0

    invoke-virtual {v2, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move v0, v4

    goto :goto_1

    .line 260
    :cond_2
    iget-object v4, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSrtTimes:Ljava/util/ArrayList;

    invoke-static {v1, v3}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->srtMs(Ljava/util/regex/Matcher;I)I

    move-result v5

    const/4 v6, 0x5

    invoke-static {v1, v6}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->srtMs(Ljava/util/regex/Matcher;I)I

    move-result v1

    filled-new-array {v5, v1}, [I

    move-result-object v1

    invoke-virtual {v4, v1}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z

    .line 261
    iget-object v1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSrtText:Ljava/util/ArrayList;

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v2

    invoke-virtual {v1, v2}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z

    .line 252
    :goto_2
    add-int/2addr v0, v3

    goto :goto_0

    .line 263
    :cond_3
    return-void
.end method

.method public static native playMovie()V
.end method

.method private static regionEquals([BI[B)Z
    .locals 4

    .line 373
    const/4 v0, 0x0

    move v1, v0

    :goto_0
    array-length v2, p2

    if-ge v1, v2, :cond_1

    add-int v2, p1, v1

    aget-byte v2, p0, v2

    aget-byte v3, p2, v1

    if-eq v2, v3, :cond_0

    return v0

    :cond_0
    add-int/lit8 v1, v1, 0x1

    goto :goto_0

    .line 374
    :cond_1
    const/4 p0, 0x1

    return p0
.end method

.method public static setZipLocation(Ljava/lang/String;)V
    .locals 0

    .line 95
    sput-object p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->sZip:Ljava/lang/String;

    .line 96
    return-void
.end method

.method private static srtMs(Ljava/util/regex/Matcher;I)I
    .locals 2

    .line 266
    invoke-virtual {p0, p1}, Ljava/util/regex/Matcher;->group(I)Ljava/lang/String;

    move-result-object v0

    invoke-static {v0}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I

    move-result v0

    mul-int/lit8 v0, v0, 0x3c

    add-int/lit8 v1, p1, 0x1

    invoke-virtual {p0, v1}, Ljava/util/regex/Matcher;->group(I)Ljava/lang/String;

    move-result-object v1

    invoke-static {v1}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I

    move-result v1

    add-int/2addr v0, v1

    mul-int/lit8 v0, v0, 0x3c

    add-int/lit8 v1, p1, 0x2

    .line 267
    invoke-virtual {p0, v1}, Ljava/util/regex/Matcher;->group(I)Ljava/lang/String;

    move-result-object v1

    invoke-static {v1}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I

    move-result v1

    add-int/2addr v0, v1

    mul-int/lit16 v0, v0, 0x3e8

    add-int/lit8 p1, p1, 0x3

    invoke-virtual {p0, p1}, Ljava/util/regex/Matcher;->group(I)Ljava/lang/String;

    move-result-object p0

    invoke-static {p0}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I

    move-result p0

    add-int/2addr v0, p0

    .line 266
    return v0
.end method

.method private static testVideo()Ljava/lang/String;
    .locals 5

    .line 151
    :try_start_0
    const-string v0, "android.os.SystemProperties"

    invoke-static {v0}, Ljava/lang/Class;->forName(Ljava/lang/String;)Ljava/lang/Class;

    move-result-object v0

    .line 152
    const-string v1, "get"

    const/4 v2, 0x1

    new-array v2, v2, [Ljava/lang/Class;

    const-class v3, Ljava/lang/String;

    const/4 v4, 0x0

    aput-object v3, v2, v4

    invoke-virtual {v0, v1, v2}, Ljava/lang/Class;->getMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;

    move-result-object v0

    const-string v1, "debug.mc4.video"

    filled-new-array {v1}, [Ljava/lang/Object;

    move-result-object v1

    const/4 v2, 0x0

    invoke-virtual {v0, v2, v1}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object v0

    check-cast v0, Ljava/lang/String;
    :try_end_0
    .catch Ljava/lang/ReflectiveOperationException; {:try_start_0 .. :try_end_0} :catch_0

    return-object v0

    .line 153
    :catch_0
    move-exception v0

    .line 154
    const-string v0, ""

    return-object v0
.end method


# virtual methods
.method protected onCreate(Landroid/os/Bundle;)V
    .locals 7

    .line 104
    invoke-super {p0, p1}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V

    .line 105
    const/4 p1, 0x0

    sput-boolean p1, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->sCompleted:Z

    .line 106
    invoke-virtual {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->getWindow()Landroid/view/Window;

    move-result-object v0

    const/16 v1, 0x480

    invoke-virtual {v0, v1}, Landroid/view/Window;->addFlags(I)V

    .line 107
    invoke-virtual {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->getWindow()Landroid/view/Window;

    move-result-object v0

    invoke-virtual {v0}, Landroid/view/Window;->getAttributes()Landroid/view/WindowManager$LayoutParams;

    move-result-object v0

    .line 108
    const/4 v1, 0x1

    iput v1, v0, Landroid/view/WindowManager$LayoutParams;->layoutInDisplayCutoutMode:I

    .line 109
    invoke-virtual {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->getWindow()Landroid/view/Window;

    move-result-object v2

    invoke-virtual {v2, v0}, Landroid/view/Window;->setAttributes(Landroid/view/WindowManager$LayoutParams;)V

    .line 110
    invoke-virtual {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->getWindow()Landroid/view/Window;

    move-result-object v0

    invoke-virtual {v0}, Landroid/view/Window;->getDecorView()Landroid/view/View;

    move-result-object v0

    const/16 v2, 0x1006

    invoke-virtual {v0, v2}, Landroid/view/View;->setSystemUiVisibility(I)V

    .line 112
    new-instance v0, Landroid/widget/FrameLayout;

    invoke-direct {v0, p0}, Landroid/widget/FrameLayout;-><init>(Landroid/content/Context;)V

    .line 113
    const/high16 v2, -0x1000000

    invoke-virtual {v0, v2}, Landroid/widget/FrameLayout;->setBackgroundColor(I)V

    .line 114
    new-instance v3, Landroid/view/SurfaceView;

    invoke-direct {v3, p0}, Landroid/view/SurfaceView;-><init>(Landroid/content/Context;)V

    iput-object v3, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mView:Landroid/view/SurfaceView;

    .line 115
    iget-object v3, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mView:Landroid/view/SurfaceView;

    new-instance v4, Landroid/widget/FrameLayout$LayoutParams;

    const/16 v5, 0x11

    const/4 v6, -0x1

    invoke-direct {v4, v6, v6, v5}, Landroid/widget/FrameLayout$LayoutParams;-><init>(III)V

    invoke-virtual {v0, v3, v4}, Landroid/widget/FrameLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    .line 118
    new-instance v3, Landroid/widget/TextView;

    invoke-direct {v3, p0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V

    iput-object v3, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSubtitle:Landroid/widget/TextView;

    .line 119
    iget-object v3, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSubtitle:Landroid/widget/TextView;

    sget-object v4, Landroid/graphics/Typeface;->SERIF:Landroid/graphics/Typeface;

    invoke-virtual {v3, v4, v1}, Landroid/widget/TextView;->setTypeface(Landroid/graphics/Typeface;I)V

    .line 120
    iget-object v3, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSubtitle:Landroid/widget/TextView;

    const v4, -0x222223

    invoke-virtual {v3, v4}, Landroid/widget/TextView;->setTextColor(I)V

    .line 121
    iget-object v3, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSubtitle:Landroid/widget/TextView;

    const/4 v4, 0x2

    const/high16 v5, 0x41900000    # 18.0f

    invoke-virtual {v3, v4, v5}, Landroid/widget/TextView;->setTextSize(IF)V

    .line 122
    iget-object v3, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSubtitle:Landroid/widget/TextView;

    const/high16 v4, 0x40800000    # 4.0f

    const/high16 v5, 0x3fc00000    # 1.5f

    invoke-virtual {v3, v4, v5, v5, v2}, Landroid/widget/TextView;->setShadowLayer(FFFI)V

    .line 123
    iget-object v2, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSubtitle:Landroid/widget/TextView;

    invoke-virtual {v2, v1}, Landroid/widget/TextView;->setGravity(I)V

    .line 124
    invoke-virtual {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->getResources()Landroid/content/res/Resources;

    move-result-object v2

    invoke-virtual {v2}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;

    move-result-object v2

    iget v2, v2, Landroid/util/DisplayMetrics;->density:F

    const/high16 v3, 0x41c00000    # 24.0f

    mul-float/2addr v2, v3

    float-to-int v2, v2

    .line 125
    iget-object v3, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSubtitle:Landroid/widget/TextView;

    div-int/lit8 v4, v2, 0x2

    invoke-virtual {v3, v2, p1, v2, v4}, Landroid/widget/TextView;->setPadding(IIII)V

    .line 126
    iget-object v2, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mSubtitle:Landroid/widget/TextView;

    new-instance v3, Landroid/widget/FrameLayout$LayoutParams;

    const/4 v4, -0x2

    const/16 v5, 0x50

    invoke-direct {v3, v6, v4, v5}, Landroid/widget/FrameLayout$LayoutParams;-><init>(III)V

    invoke-virtual {v0, v2, v3}, Landroid/widget/FrameLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    .line 128
    invoke-virtual {p0, v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->setContentView(Landroid/view/View;)V

    .line 130
    invoke-virtual {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->getIntent()Landroid/content/Intent;

    move-result-object v0

    const-string v2, "video_name"

    invoke-virtual {v0, v2}, Landroid/content/Intent;->getStringExtra(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0

    .line 131
    invoke-virtual {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->getIntent()Landroid/content/Intent;

    move-result-object v2

    const-string v3, "isLogo"

    invoke-virtual {v2, v3}, Landroid/content/Intent;->getStringExtra(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v2

    const-string v3, "false"

    invoke-virtual {v3, v2}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    xor-int/2addr v2, v1

    iput-boolean v2, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mLogo:Z

    .line 132
    if-nez v0, :cond_0

    const/4 v0, 0x0

    goto :goto_0

    :cond_0
    const/16 v2, 0x2f

    invoke-virtual {v0, v2}, Ljava/lang/String;->lastIndexOf(I)I

    move-result v2

    add-int/2addr v2, v1

    invoke-virtual {v0, v2}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v0

    .line 135
    :goto_0
    invoke-static {}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->testVideo()Ljava/lang/String;

    move-result-object v1

    .line 136
    iget-boolean v2, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mLogo:Z

    if-eqz v2, :cond_1

    invoke-virtual {v1}, Ljava/lang/String;->isEmpty()Z

    move-result v2

    if-nez v2, :cond_1

    .line 137
    nop

    .line 138
    iput-boolean p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mLogo:Z

    move-object v0, v1

    .line 140
    :cond_1
    new-instance p1, Ljava/lang/StringBuilder;

    invoke-direct {p1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "video: "

    invoke-virtual {p1, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    const-string v1, " (logo "

    invoke-virtual {p1, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    iget-boolean v1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mLogo:Z

    invoke-virtual {p1, v1}, Ljava/lang/StringBuilder;->append(Z)Ljava/lang/StringBuilder;

    move-result-object p1

    const-string v1, ", lingua "

    invoke-virtual {p1, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->getIntent()Landroid/content/Intent;

    move-result-object v1

    const-string v2, "language"

    invoke-virtual {v1, v2}, Landroid/content/Intent;->getStringExtra(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    invoke-virtual {p1, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    const-string v1, ")"

    invoke-virtual {p1, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p1

    const-string v1, "MC4"

    invoke-static {v1, p1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    .line 141
    if-eqz v0, :cond_4

    invoke-direct {p0, v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->open(Ljava/lang/String;)Z

    move-result p1

    if-nez p1, :cond_2

    goto :goto_1

    .line 145
    :cond_2
    iget-boolean p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mLogo:Z

    if-nez p1, :cond_3

    invoke-virtual {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->getIntent()Landroid/content/Intent;

    move-result-object p1

    invoke-virtual {p1, v2}, Landroid/content/Intent;->getStringExtra(Ljava/lang/String;)Ljava/lang/String;

    move-result-object p1

    invoke-direct {p0, v0, p1}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->loadSubtitles(Ljava/lang/String;Ljava/lang/String;)V

    .line 146
    :cond_3
    iget-object p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mView:Landroid/view/SurfaceView;

    invoke-virtual {p1}, Landroid/view/SurfaceView;->getHolder()Landroid/view/SurfaceHolder;

    move-result-object p1

    invoke-interface {p1, p0}, Landroid/view/SurfaceHolder;->addCallback(Landroid/view/SurfaceHolder$Callback;)V

    .line 147
    return-void

    .line 142
    :cond_4
    :goto_1
    invoke-direct {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->done()V

    .line 143
    return-void
.end method

.method public onKeyDown(ILandroid/view/KeyEvent;)Z
    .locals 1

    .line 306
    const/4 v0, 0x4

    if-eq p1, v0, :cond_1

    invoke-super {p0, p1, p2}, Landroid/app/Activity;->onKeyDown(ILandroid/view/KeyEvent;)Z

    move-result p1

    if-eqz p1, :cond_0

    goto :goto_0

    :cond_0
    const/4 p1, 0x0

    goto :goto_1

    :cond_1
    :goto_0
    const/4 p1, 0x1

    :goto_1
    return p1
.end method

.method protected onPause()V
    .locals 1

    .line 287
    invoke-super {p0}, Landroid/app/Activity;->onPause()V

    .line 288
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    if-eqz v0, :cond_0

    iget-boolean v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPrepared:Z

    if-eqz v0, :cond_0

    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    invoke-virtual {v0}, Landroid/media/MediaPlayer;->isPlaying()Z

    move-result v0

    if-eqz v0, :cond_0

    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    invoke-virtual {v0}, Landroid/media/MediaPlayer;->pause()V

    .line 289
    :cond_0
    return-void
.end method

.method protected onResume()V
    .locals 1

    .line 293
    invoke-super {p0}, Landroid/app/Activity;->onResume()V

    .line 294
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    if-eqz v0, :cond_0

    iget-boolean v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPrepared:Z

    if-eqz v0, :cond_0

    iget-boolean v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mDone:Z

    if-nez v0, :cond_0

    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    invoke-virtual {v0}, Landroid/media/MediaPlayer;->start()V

    .line 295
    :cond_0
    return-void
.end method

.method public onTouchEvent(Landroid/view/MotionEvent;)Z
    .locals 2

    .line 300
    iget-boolean v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mLogo:Z

    const/4 v1, 0x1

    if-nez v0, :cond_0

    invoke-virtual {p1}, Landroid/view/MotionEvent;->getActionMasked()I

    move-result p1

    if-ne p1, v1, :cond_0

    invoke-direct {p0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->done()V

    .line 301
    :cond_0
    return v1
.end method

.method public surfaceChanged(Landroid/view/SurfaceHolder;III)V
    .locals 0

    .line 278
    return-void
.end method

.method public surfaceCreated(Landroid/view/SurfaceHolder;)V
    .locals 1

    .line 272
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    if-eqz v0, :cond_2

    iget-boolean v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mDone:Z

    if-eqz v0, :cond_0

    goto :goto_0

    .line 273
    :cond_0
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    invoke-virtual {v0, p1}, Landroid/media/MediaPlayer;->setDisplay(Landroid/view/SurfaceHolder;)V

    .line 274
    iget-boolean p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPrepared:Z

    if-nez p1, :cond_1

    iget-object p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    invoke-virtual {p1}, Landroid/media/MediaPlayer;->prepareAsync()V

    .line 275
    :cond_1
    return-void

    .line 272
    :cond_2
    :goto_0
    return-void
.end method

.method public surfaceDestroyed(Landroid/view/SurfaceHolder;)V
    .locals 1

    .line 282
    iget-object p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    if-eqz p1, :cond_0

    iget-object p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->mPlayer:Landroid/media/MediaPlayer;

    const/4 v0, 0x0

    invoke-virtual {p1, v0}, Landroid/media/MediaPlayer;->setDisplay(Landroid/view/SurfaceHolder;)V

    .line 283
    :cond_0
    return-void
.end method
