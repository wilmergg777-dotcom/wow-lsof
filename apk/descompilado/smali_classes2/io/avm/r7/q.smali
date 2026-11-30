.class public final Lio/avm/r7/q;
.super Ljava/lang/Object;
.source "SourceFile"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public final synthetic a:Landroid/content/SharedPreferences;

.field public final synthetic b:Ljava/lang/String;

.field public final synthetic c:Landroid/content/pm/PackageInfo;


# direct methods
.method public constructor <init>(Landroid/content/SharedPreferences;Ljava/lang/String;Landroid/content/pm/PackageInfo;)V
    .locals 0

    .line 1
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lio/avm/r7/q;->a:Landroid/content/SharedPreferences;

    iput-object p2, p0, Lio/avm/r7/q;->b:Ljava/lang/String;

    iput-object p3, p0, Lio/avm/r7/q;->c:Landroid/content/pm/PackageInfo;

    return-void
.end method


# virtual methods
.method public final run()V
    .locals 11

    .line 1
    iget-object v0, p0, Lio/avm/r7/q;->a:Landroid/content/SharedPreferences;

    .line 2
    .line 3
    :try_start_0
    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J

    .line 4
    .line 5
    .line 6
    move-result-wide v1

    .line 7
    const/4 v3, 0x0

    .line 8
    invoke-static {v3}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 9
    .line 10
    .line 11
    move-result-object v4

    .line 12
    const-wide/16 v5, 0x0

    .line 13
    .line 14
    invoke-interface {v0, v4, v5, v6}, Landroid/content/SharedPreferences;->getLong(Ljava/lang/String;J)J

    .line 15
    .line 16
    .line 17
    move-result-wide v7
    :try_end_0
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_0} :catch_2

    .line 18
    cmp-long v4, v7, v5

    .line 19
    .line 20
    if-lez v4, :cond_0

    .line 21
    .line 22
    cmp-long v4, v1, v7

    .line 23
    .line 24
    if-ltz v4, :cond_0

    .line 25
    .line 26
    sub-long/2addr v1, v7

    .line 27
    const-wide/32 v4, 0xdbba0

    .line 28
    .line 29
    .line 30
    cmp-long v6, v1, v4

    .line 31
    .line 32
    if-gez v6, :cond_0

    .line 33
    .line 34
    const/4 v1, 0x1

    .line 35
    goto :goto_0

    .line 36
    :cond_0
    const/4 v1, 0x0

    .line 37
    :goto_0
    const/16 v2, 0x113

    .line 38
    .line 39
    iget-object v4, p0, Lio/avm/r7/q;->b:Ljava/lang/String;

    .line 40
    .line 41
    if-eqz v1, :cond_1

    .line 42
    .line 43
    :try_start_1
    invoke-static {v2}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 44
    .line 45
    .line 46
    move-result-object v1

    .line 47
    const-string v5, ""

    .line 48
    .line 49
    invoke-interface {v0, v1, v5}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    .line 50
    .line 51
    .line 52
    move-result-object v1

    .line 53
    invoke-virtual {v1}, Ljava/lang/String;->isEmpty()Z

    .line 54
    .line 55
    .line 56
    move-result v5
    :try_end_1
    .catch Ljava/lang/Exception; {:try_start_1 .. :try_end_1} :catch_2

    .line 57
    if-nez v5, :cond_1

    .line 58
    .line 59
    :try_start_2
    invoke-static {v1, v4}, Lio/avm/r7/s;->i(Ljava/lang/String;Ljava/lang/String;)Lorg/json/JSONObject;

    .line 60
    .line 61
    .line 62
    move-result-object v1
    :try_end_2
    .catch Ljava/lang/Exception; {:try_start_2 .. :try_end_2} :catch_0

    .line 63
    goto :goto_1

    .line 64
    :catch_0
    :cond_1
    const/4 v1, 0x0

    .line 65
    :goto_1
    if-nez v1, :cond_4

    .line 66
    .line 67
    :try_start_3
    sget-object v5, Lio/avm/r7/s;->b:Ljava/lang/String;

    .line 68
    .line 69
    sget-object v6, Lio/avm/r7/s;->c:Ljava/lang/String;

    .line 70
    .line 71
    filled-new-array {v5, v6}, [Ljava/lang/String;

    .line 72
    .line 73
    .line 74
    move-result-object v5
    :try_end_3
    .catch Ljava/lang/Exception; {:try_start_3 .. :try_end_3} :catch_2

    .line 75
    const/4 v6, 0x0

    .line 76
    :goto_2
    const/4 v7, 0x2

    .line 77
    if-ge v6, v7, :cond_4

    .line 78
    .line 79
    :try_start_4
    new-instance v7, Ljava/lang/StringBuilder;

    .line 80
    .line 81
    invoke-direct {v7}, Ljava/lang/StringBuilder;-><init>()V

    .line 82
    .line 83
    .line 84
    aget-object v8, v5, v6

    .line 85
    .line 86
    invoke-virtual {v7, v8}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    .line 87
    .line 88
    .line 89
    invoke-virtual {v7, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    .line 90
    .line 91
    .line 92
    const/16 v8, 0x114

    .line 93
    .line 94
    invoke-static {v8}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 95
    .line 96
    .line 97
    move-result-object v8

    .line 98
    invoke-virtual {v7, v8}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    .line 99
    .line 100
    .line 101
    invoke-virtual {v7}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    .line 102
    .line 103
    .line 104
    move-result-object v7

    .line 105
    invoke-static {v7}, Lio/avm/r7/s;->a(Ljava/lang/String;)Ljava/lang/String;

    .line 106
    .line 107
    .line 108
    move-result-object v7

    .line 109
    invoke-static {v7, v4}, Lio/avm/r7/s;->i(Ljava/lang/String;Ljava/lang/String;)Lorg/json/JSONObject;

    .line 110
    .line 111
    .line 112
    move-result-object v1

    .line 113
    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    .line 114
    .line 115
    .line 116
    move-result-object v8

    .line 117
    invoke-static {v2}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 118
    .line 119
    .line 120
    move-result-object v9

    .line 121
    invoke-interface {v8, v9, v7}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    .line 122
    .line 123
    .line 124
    move-result-object v7

    .line 125
    invoke-static {v3}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 126
    .line 127
    .line 128
    move-result-object v8

    .line 129
    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J

    .line 130
    .line 131
    .line 132
    move-result-wide v9

    .line 133
    invoke-interface {v7, v8, v9, v10}, Landroid/content/SharedPreferences$Editor;->putLong(Ljava/lang/String;J)Landroid/content/SharedPreferences$Editor;

    .line 134
    .line 135
    .line 136
    move-result-object v7

    .line 137
    invoke-interface {v7}, Landroid/content/SharedPreferences$Editor;->apply()V

    .line 138
    .line 139
    .line 140
    sget-object v7, Lio/avm/r7/s;->a:Ljava/lang/String;

    .line 141
    .line 142
    new-instance v8, Ljava/lang/StringBuilder;

    .line 143
    .line 144
    invoke-direct {v8}, Ljava/lang/StringBuilder;-><init>()V

    .line 145
    .line 146
    .line 147
    const/16 v9, 0x115

    .line 148
    .line 149
    invoke-static {v9}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 150
    .line 151
    .line 152
    move-result-object v9

    .line 153
    invoke-virtual {v8, v9}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    .line 154
    .line 155
    .line 156
    if-nez v6, :cond_2

    .line 157
    .line 158
    const/16 v9, 0x116

    .line 159
    .line 160
    invoke-static {v9}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 161
    .line 162
    .line 163
    move-result-object v9

    .line 164
    goto :goto_3

    .line 165
    :cond_2
    const/16 v9, 0x117

    .line 166
    .line 167
    invoke-static {v9}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 168
    .line 169
    .line 170
    move-result-object v9

    .line 171
    :goto_3
    invoke-virtual {v8, v9}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    .line 172
    .line 173
    .line 174
    invoke-virtual {v8}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    .line 175
    .line 176
    .line 177
    move-result-object v8

    .line 178
    invoke-static {v7, v8}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    :try_end_4
    .catch Ljava/lang/Exception; {:try_start_4 .. :try_end_4} :catch_1

    .line 179
    .line 180
    .line 181
    goto :goto_5

    .line 182
    :catch_1
    :try_start_5
    sget-object v7, Lio/avm/r7/s;->a:Ljava/lang/String;

    .line 183
    .line 184
    new-instance v8, Ljava/lang/StringBuilder;

    .line 185
    .line 186
    invoke-direct {v8}, Ljava/lang/StringBuilder;-><init>()V

    .line 187
    .line 188
    .line 189
    if-nez v6, :cond_3

    .line 190
    .line 191
    const/16 v9, 0x118

    .line 192
    .line 193
    invoke-static {v9}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 194
    .line 195
    .line 196
    move-result-object v9

    .line 197
    goto :goto_4

    .line 198
    :cond_3
    const/16 v9, 0x119

    .line 199
    .line 200
    invoke-static {v9}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 201
    .line 202
    .line 203
    move-result-object v9

    .line 204
    :goto_4
    invoke-virtual {v8, v9}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    .line 205
    .line 206
    .line 207
    const/16 v9, 0x11a

    .line 208
    .line 209
    invoke-static {v9}, Lio/avm/r7/m;->m(I)Ljava/lang/String;

    .line 210
    .line 211
    .line 212
    move-result-object v9

    .line 213
    invoke-virtual {v8, v9}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    .line 214
    .line 215
    .line 216
    invoke-virtual {v8}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    .line 217
    .line 218
    .line 219
    move-result-object v8

    .line 220
    invoke-static {v7, v8}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I

    .line 221
    .line 222
    .line 223
    add-int/lit8 v6, v6, 0x1

    .line 224
    .line 225
    goto/16 :goto_2

    .line 226
    .line 227
    :cond_4
    :goto_5
    sget-object v0, Lio/avm/r7/s;->d:Landroid/os/Handler;

    .line 228
    .line 229
    new-instance v2, Lio/avm/r7/p;

    .line 230
    .line 231
    invoke-direct {v2, p0, v1}, Lio/avm/r7/p;-><init>(Lio/avm/r7/q;Lorg/json/JSONObject;)V

    .line 232
    .line 233
    .line 234
    invoke-virtual {v0, v2}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z
    :try_end_5
    .catch Ljava/lang/Exception; {:try_start_5 .. :try_end_5} :catch_2

    .line 235
    .line 236
    .line 237
    goto :goto_6

    .line 238
    :catch_2
    invoke-static {}, Lio/avm/r7/s;->b()V

    .line 239
    .line 240
    .line 241
    :goto_6
    return-void
.end method
