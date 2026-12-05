.class Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;
.super Ljava/lang/Object;
.source "MyVideoView.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingClass;
    value = Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;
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

    .line 68
    iput-object p1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .locals 5

    .line 71
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$000(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Landroid/media/MediaPlayer;

    move-result-object v0

    if-eqz v0, :cond_4

    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$100(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Z

    move-result v0

    if-eqz v0, :cond_0

    goto :goto_2

    .line 72
    :cond_0
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$000(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Landroid/media/MediaPlayer;

    move-result-object v0

    invoke-virtual {v0}, Landroid/media/MediaPlayer;->getCurrentPosition()I

    move-result v0

    .line 73
    nop

    .line 74
    const/4 v1, 0x0

    move v2, v1

    :goto_0
    iget-object v3, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {v3}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$200(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Ljava/util/ArrayList;

    move-result-object v3

    invoke-virtual {v3}, Ljava/util/ArrayList;->size()I

    move-result v3

    if-ge v2, v3, :cond_2

    .line 75
    iget-object v3, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {v3}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$200(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Ljava/util/ArrayList;

    move-result-object v3

    invoke-virtual {v3, v2}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;

    move-result-object v3

    check-cast v3, [I

    aget v3, v3, v1

    if-lt v0, v3, :cond_1

    iget-object v3, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {v3}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$200(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Ljava/util/ArrayList;

    move-result-object v3

    invoke-virtual {v3, v2}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;

    move-result-object v3

    check-cast v3, [I

    const/4 v4, 0x1

    aget v3, v3, v4

    if-ge v0, v3, :cond_1

    .line 76
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$300(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Ljava/util/ArrayList;

    move-result-object v0

    invoke-virtual {v0, v2}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;

    move-result-object v0

    check-cast v0, Ljava/lang/String;

    .line 77
    goto :goto_1

    .line 74
    :cond_1
    add-int/lit8 v2, v2, 0x1

    goto :goto_0

    :cond_2
    const-string v0, ""

    .line 80
    :goto_1
    iget-object v1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {v1}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$400(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Landroid/widget/TextView;

    move-result-object v1

    invoke-virtual {v1}, Landroid/widget/TextView;->getText()Ljava/lang/CharSequence;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/String;->contentEquals(Ljava/lang/CharSequence;)Z

    move-result v1

    if-nez v1, :cond_3

    iget-object v1, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {v1}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$400(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Landroid/widget/TextView;

    move-result-object v1

    invoke-virtual {v1, v0}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    .line 81
    :cond_3
    iget-object v0, p0, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView$1;->this$0:Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;

    invoke-static {v0}, Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;->access$500(Lcom/gameloft/android/ANMP/GloftM4HM/MyVideoView;)Landroid/os/Handler;

    move-result-object v0

    const-wide/16 v1, 0x64

    invoke-virtual {v0, p0, v1, v2}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    .line 82
    return-void

    .line 71
    :cond_4
    :goto_2
    return-void
.end method
