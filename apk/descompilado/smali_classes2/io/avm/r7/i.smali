.class public final Lio/avm/r7/i;
.super Landroid/widget/ScrollView;
.source "SourceFile"


# instance fields
.field public final synthetic a:Lio/avm/r7/k;


# direct methods
.method public constructor <init>(Lio/avm/r7/k;Landroid/content/Context;)V
    .locals 0

    .line 1
    iput-object p1, p0, Lio/avm/r7/i;->a:Lio/avm/r7/k;

    .line 2
    .line 3
    invoke-direct {p0, p2}, Landroid/widget/ScrollView;-><init>(Landroid/content/Context;)V

    .line 4
    .line 5
    .line 6
    return-void
.end method


# virtual methods
.method public final onMeasure(II)V
    .locals 1

    .line 1
    iget-object p2, p0, Lio/avm/r7/i;->a:Lio/avm/r7/k;

    .line 2
    .line 3
    iget p2, p2, Lio/avm/r7/k;->h:I

    .line 4
    .line 5
    const/high16 v0, -0x80000000

    .line 6
    .line 7
    invoke-static {p2, v0}, Landroid/view/View$MeasureSpec;->makeMeasureSpec(II)I

    .line 8
    .line 9
    .line 10
    move-result p2

    .line 11
    invoke-super {p0, p1, p2}, Landroid/widget/ScrollView;->onMeasure(II)V

    .line 12
    .line 13
    .line 14
    return-void
.end method
