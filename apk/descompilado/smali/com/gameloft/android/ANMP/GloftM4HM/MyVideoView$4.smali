.class Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$4;
.super Ljava/lang/Object;
.source "MyVideoView.java"

# interfaces
.implements Landroid/media/MediaPlayer$OnCompletionListener;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->open(Ljava/lang/String;)Z
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;


# direct methods
.method constructor <init>(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)V
    .locals 0
    .annotation system Ldalvik/annotation/MethodParameters;
        accessFlags = {
            0x8010
        }
        names = {
            null
        }
    .end annotation

    .line 183
    iput-object p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$4;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public onCompletion(Landroid/media/MediaPlayer;)V
    .locals 0

    .line 186
    iget-object p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$4;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {p1}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$900(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)V

    .line 187
    return-void
.end method
